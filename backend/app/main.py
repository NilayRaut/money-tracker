"""
BOA-Tracker Main Application
FastAPI entry point — wires all modules together
"""

import os
from collections import defaultdict
from datetime import datetime, timedelta, date, timezone
from typing import Optional

from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from .config import settings
from . import db as db_module
from .db import init_db, get_db, Transaction, MerchantCache
from .plaid_client import PlaidClient
from .categorize import Categorizer
from .alerts import AlertEngine
from .digest import DigestGenerator
from .api import router as api_router

app = FastAPI(title="BOA-Tracker", version="0.1.0")

# --- CORS ---
origins = [o.strip() for o in settings.ALLOWED_ORIGINS.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Module-level singletons (initialized at startup) ---
plaid_client: Optional[PlaidClient] = None
categorizer: Optional[Categorizer] = None
alert_engine: Optional[AlertEngine] = None
digest_gen: Optional[DigestGenerator] = None
scheduler: Optional[BackgroundScheduler] = None


# ─────────────────────────────────────────────────────────────────────
# STARTUP / SHUTDOWN
# ─────────────────────────────────────────────────────────────────────

@app.on_event("startup")
def on_startup():
    global plaid_client, categorizer, alert_engine, digest_gen, scheduler

    # Ensure data directory exists for SQLite
    os.makedirs("data", exist_ok=True)

    # Initialize database (creates tables if not present)
    init_db(settings.DATABASE_URL)
    print("[startup] Database initialized")

    # Plaid client (credentials only — access_token passed per-call)
    plaid_client = PlaidClient(
        client_id=settings.PLAID_CLIENT_ID,
        secret=settings.PLAID_SECRET,
        environment=settings.PLAID_ENV,
    )
    print("[startup] Plaid client ready")

    # Categorizer
    categorizer = Categorizer(api_key=settings.ANTHROPIC_API_KEY)
    print("[startup] Categorizer ready")

    # Alert engine
    alert_engine = AlertEngine(
        api_key=settings.RESEND_API_KEY,
        from_email=settings.RESEND_FROM_EMAIL,
        alert_email=settings.ALERT_EMAIL,
    )
    print("[startup] Alert engine ready")

    # Digest generator
    digest_gen = DigestGenerator()

    # APScheduler — sync every 6h + weekly digest Sunday 9am
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        scheduled_sync,
        trigger=CronTrigger(hour="*/6"),
        id="auto_sync",
        replace_existing=True,
    )
    scheduler.add_job(
        scheduled_digest,
        trigger=CronTrigger(day_of_week="sun", hour=9, minute=0),
        id="weekly_digest",
        replace_existing=True,
    )
    scheduler.start()
    print("[startup] Scheduler started (sync every 6h, digest Sunday 9am)")


@app.on_event("shutdown")
def on_shutdown():
    if scheduler and scheduler.running:
        scheduler.shutdown(wait=False)
        print("[shutdown] Scheduler stopped")


# ─────────────────────────────────────────────────────────────────────
# HEALTH
# ─────────────────────────────────────────────────────────────────────

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "version": "0.1.0",
        "plaid_configured": settings.PLAID_ACCESS_TOKEN is not None,
    }


@app.get("/")
def root():
    return {"message": "BOA-Tracker API", "version": "0.1.0"}


# ─────────────────────────────────────────────────────────────────────
# PLAID LINK FLOW  (one-time setup to get PLAID_ACCESS_TOKEN)
# ─────────────────────────────────────────────────────────────────────

@app.post("/link/token")
def create_link_token():
    """Step 1: create a link_token to initialize Plaid Link JS."""
    if not plaid_client:
        raise HTTPException(status_code=503, detail="Plaid client not ready")
    try:
        link_token = plaid_client.create_link_token()
        return {"link_token": link_token}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/link/exchange")
async def exchange_token(request: Request):
    """Step 2: exchange public_token for access_token.

    Body: {"public_token": "public-sandbox-..."}
    Returns access_token — copy it into .env as PLAID_ACCESS_TOKEN, then restart.
    """
    if not plaid_client:
        raise HTTPException(status_code=503, detail="Plaid client not ready")
    body = await request.json()
    public_token = body.get("public_token")
    if not public_token:
        raise HTTPException(status_code=400, detail="public_token required")
    try:
        access_token = plaid_client.exchange_public_token(public_token)
        # Update running settings so /sync works immediately without restart
        settings.PLAID_ACCESS_TOKEN = access_token
        print(f"[link/exchange] Access token received. Add to .env: PLAID_ACCESS_TOKEN={access_token}")
        return {
            "access_token": access_token,
            "message": "Copy access_token into backend/.env as PLAID_ACCESS_TOKEN, then restart the server.",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────────────────────────────────
# SYNC
# ─────────────────────────────────────────────────────────────────────

@app.post("/sync")
def trigger_sync(db: Session = Depends(get_db)):
    """Manually trigger a full transaction sync from Plaid."""
    if not settings.PLAID_ACCESS_TOKEN:
        raise HTTPException(
            status_code=400,
            detail="PLAID_ACCESS_TOKEN not set. Complete the Link flow first: POST /link/token",
        )
    return _do_sync(db)


def scheduled_sync():
    """Called by APScheduler every 6 hours."""
    if not settings.PLAID_ACCESS_TOKEN:
        print("[sync] Skipping — PLAID_ACCESS_TOKEN not set")
        return
    if db_module.SessionLocal is None:
        print("[sync] Skipping — DB not initialized")
        return
    db = db_module.SessionLocal()
    try:
        result = _do_sync(db)
        print(f"[sync] Scheduled sync complete: {result}")
    finally:
        db.close()


def _do_sync(db: Session) -> dict:
    """Core sync: pull Plaid transactions, categorize, save, run alert checks."""
    access_token = settings.PLAID_ACCESS_TOKEN
    transactions_added = plaid_client.get_all_transactions(access_token)

    new_merchant_names = []

    for txn in transactions_added:
        plaid_id = txn["transaction_id"]
        if db.query(Transaction).filter_by(plaid_id=plaid_id).first():
            continue  # already in DB

        merchant_raw = txn.get("merchant_name") or txn.get("name") or ""
        merchant_clean = categorizer.clean_merchant_name(merchant_raw) if merchant_raw else ""

        # Check merchant cache for existing category
        cached = db.query(MerchantCache).filter_by(raw_name=merchant_raw).first()
        category = cached.category if cached else None

        if not category and merchant_clean:
            new_merchant_names.append(merchant_raw)
            category = "Other"  # filled in during batch below

        txn_date = txn.get("date")
        if isinstance(txn_date, str):
            txn_date = datetime.strptime(txn_date, "%Y-%m-%d")

        db.add(Transaction(
            plaid_id=plaid_id,
            date=txn_date,
            description=txn.get("name", ""),
            merchant_name=merchant_clean or merchant_raw,
            amount=float(txn.get("amount", 0)),
            category=category or "Other",
            is_recurring=False,
        ))

    db.commit()

    # Batch-categorize uncached merchants (max 25 per API call)
    if new_merchant_names:
        unique_merchants = list(set(new_merchant_names))
        for i in range(0, len(unique_merchants), 25):
            batch = unique_merchants[i:i + 25]
            categories = categorizer.batch_categorize(batch)

            for raw_name, cat in categories.items():
                clean = categorizer.clean_merchant_name(raw_name)

                # Upsert merchant cache
                cached = db.query(MerchantCache).filter_by(raw_name=raw_name).first()
                if cached:
                    cached.category = cat
                    cached.last_seen = datetime.now(timezone.utc)
                else:
                    db.add(MerchantCache(raw_name=raw_name, clean_name=clean, category=cat))

                # Back-fill category on newly inserted transactions
                db.query(Transaction).filter(
                    Transaction.merchant_name == clean,
                    Transaction.category == "Other",
                ).update({"category": cat})

        db.commit()

    _run_alert_checks(db)

    return {
        "added": len(transactions_added),
        "new_merchants_categorized": len(new_merchant_names),
    }


def _run_alert_checks(db: Session):
    """Check budget thresholds and fire email alerts if crossed."""
    if not alert_engine:
        return

    today = date.today()
    month_start = datetime(today.year, today.month, 1)
    week_start_date = today - timedelta(days=today.weekday())
    week_start_dt = datetime.combine(week_start_date, datetime.min.time())

    monthly_rows = db.query(Transaction).filter(
        Transaction.date >= month_start,
        Transaction.amount > 0,
    ).all()
    total_spent = sum(float(t.amount) for t in monthly_rows)

    weekly_takeout = db.query(Transaction).filter(
        Transaction.date >= week_start_dt,
        Transaction.category == "Takeout/Delivery",
        Transaction.amount > 0,
    ).all()
    food_spent = sum(float(t.amount) for t in weekly_takeout)

    alert_engine.check_monthly_budget(total_spent, settings.MONTHLY_BUDGET, settings.WARN_THRESHOLD)
    alert_engine.check_weekly_takeout(food_spent, settings.FOOD_WEEKLY_LIMIT, settings.WARN_THRESHOLD)


# ─────────────────────────────────────────────────────────────────────
# PLAID WEBHOOK
# ─────────────────────────────────────────────────────────────────────

@app.post("/webhook/plaid")
async def plaid_webhook(request: Request, db: Session = Depends(get_db)):
    """Receive Plaid webhooks and trigger sync on TRANSACTIONS events."""
    body = await request.json()
    webhook_type = body.get("webhook_type", "")
    webhook_code = body.get("webhook_code", "")
    print(f"[webhook] {webhook_type}/{webhook_code}")

    if webhook_type == "TRANSACTIONS" and settings.PLAID_ACCESS_TOKEN:
        result = _do_sync(db)
        print(f"[webhook] Sync triggered: {result}")

    return {"received": True}


# ─────────────────────────────────────────────────────────────────────
# WEEKLY DIGEST (scheduled)
# ─────────────────────────────────────────────────────────────────────

def scheduled_digest():
    """Called by APScheduler every Sunday at 9am."""
    if db_module.SessionLocal is None or not alert_engine or not digest_gen:
        return
    db = db_module.SessionLocal()
    try:
        today = date.today()
        week_start = today - timedelta(days=6)
        last_week_start = week_start - timedelta(days=7)
        last_week_end = week_start - timedelta(days=1)

        def week_rows(start, end):
            s = datetime.combine(start, datetime.min.time())
            e = datetime.combine(end, datetime.max.time())
            return db.query(Transaction).filter(
                Transaction.date >= s,
                Transaction.date <= e,
                Transaction.amount > 0,
            ).all()

        this_rows = week_rows(week_start, today)
        last_rows = week_rows(last_week_start, last_week_end)

        this_spent = sum(float(t.amount) for t in this_rows)
        last_spent = sum(float(t.amount) for t in last_rows)
        takeout_spent = sum(float(t.amount) for t in this_rows if t.category == "Takeout/Delivery")

        cat_breakdown: dict = defaultdict(float)
        for t in this_rows:
            cat_breakdown[t.category or "Other"] += float(t.amount)

        last_breakdown: dict = defaultdict(float)
        for t in last_rows:
            last_breakdown[t.category or "Other"] += float(t.amount)

        projection = round((this_spent / 7) * 30, 2) if this_spent > 0 else 0

        subject, body_text = digest_gen.generate_weekly_digest(
            week_start=datetime.combine(week_start, datetime.min.time()),
            week_end=datetime.combine(today, datetime.min.time()),
            total_spent=this_spent,
            last_week_spent=last_spent,
            takeout_spent=takeout_spent,
            takeout_limit=settings.FOOD_WEEKLY_LIMIT,
            category_breakdown=dict(cat_breakdown),
            biggest_change=digest_gen.find_biggest_change(dict(cat_breakdown), dict(last_breakdown)),
            projection=projection,
        )
        alert_engine.send_email(subject, body_text)
        print(f"[digest] Sent: {subject}")
    finally:
        db.close()


# ─────────────────────────────────────────────────────────────────────
# DASHBOARD API ROUTES
# ─────────────────────────────────────────────────────────────────────

app.include_router(api_router, prefix="/api")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
