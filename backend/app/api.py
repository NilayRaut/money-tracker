"""
BOA-Tracker API Endpoints
SQLAlchemy-backed routes for dashboard consumption
"""

from collections import defaultdict
from datetime import datetime, timedelta, date
from typing import Dict, List, Any, Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .config import settings
from .db import get_db, Transaction

router = APIRouter()


def _month_start() -> datetime:
    today = date.today()
    return datetime(today.year, today.month, 1)


def _week_bounds() -> tuple:
    """Return (week_start, week_end) as date for Mon–Sun of current week."""
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    return week_start, week_end


@router.get("/budget")
def get_budget(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Budget summary for the current month."""
    today = date.today()
    month_start = _month_start()

    rows = db.query(Transaction).filter(Transaction.date >= month_start).all()

    total_spent = sum(float(t.amount) for t in rows if float(t.amount) > 0)
    income = sum(abs(float(t.amount)) for t in rows if float(t.amount) < 0)
    food_spent = sum(
        float(t.amount) for t in rows
        if float(t.amount) > 0 and t.category == "Takeout/Delivery"
    )

    # Project end-of-month spend based on daily average so far
    elapsed = today.day
    days_in_month = (datetime(today.year, today.month % 12 + 1, 1) - timedelta(days=1)).day if today.month < 12 else 31
    projection = round((total_spent / elapsed) * days_in_month, 2) if elapsed > 0 else 0
    days_left = days_in_month - today.day

    return {
        "total_spent": round(total_spent, 2),
        "monthly_budget": settings.MONTHLY_BUDGET,
        "days_left": days_left,
        "food_spent": round(food_spent, 2),
        "income": round(income, 2),
        "projection": projection,
    }


@router.get("/takeout")
def get_takeout(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """This week's takeout/delivery orders (Mon–Sun)."""
    week_start, week_end = _week_bounds()
    start_dt = datetime.combine(week_start, datetime.min.time())
    end_dt = datetime.combine(week_end, datetime.max.time())

    rows = (
        db.query(Transaction)
        .filter(
            Transaction.date >= start_dt,
            Transaction.date <= end_dt,
            Transaction.category == "Takeout/Delivery",
            Transaction.amount > 0,
        )
        .order_by(Transaction.date.desc())
        .all()
    )

    week_spent = sum(float(t.amount) for t in rows)

    return {
        "week_spent": round(week_spent, 2),
        "weekly_limit": settings.FOOD_WEEKLY_LIMIT,
        "orders": [
            {
                "date": t.date.strftime("%Y-%m-%d"),
                "merchant": t.merchant_name or t.description or "Unknown",
                "amount": round(float(t.amount), 2),
            }
            for t in rows
        ],
    }


@router.get("/transactions")
def get_transactions(
    category: Optional[str] = None,
    merchant: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    """All transactions with optional category/merchant filters, ordered by date."""
    query = db.query(Transaction).order_by(Transaction.date.desc())

    if category:
        query = query.filter(Transaction.category == category)
    if merchant:
        query = query.filter(Transaction.merchant_name.ilike(f"%{merchant}%"))

    return [
        {
            "date": t.date.strftime("%Y-%m-%d"),
            "merchant": t.merchant_name or t.description or "Unknown",
            "description": t.description or "",
            "category": t.category or "Other",
            "amount": round(float(t.amount), 2),
        }
        for t in query.limit(limit).all()
    ]


@router.get("/subscriptions")
def get_subscriptions(db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    """Detect recurring charges: same merchant categorized as Subscriptions, seen in 2+ months."""
    rows = (
        db.query(Transaction)
        .filter(Transaction.category == "Subscriptions", Transaction.amount > 0)
        .order_by(Transaction.merchant_name, Transaction.date.desc())
        .all()
    )

    by_merchant: Dict[str, list] = defaultdict(list)
    for t in rows:
        key = t.merchant_name or t.description or "Unknown"
        by_merchant[key].append(t)

    results = []
    for merchant_name, txns in by_merchant.items():
        months_seen = {t.date.strftime("%Y-%m") for t in txns}
        if len(months_seen) < 2:
            continue
        latest = txns[0]
        results.append({
            "merchant": merchant_name,
            "amount": round(float(latest.amount), 2),
            "last_charged": latest.date.strftime("%Y-%m-%d"),
            "months_detected": len(months_seen),
        })

    results.sort(key=lambda x: x["amount"], reverse=True)
    return results


@router.get("/week-over-week")
def get_week_over_week(db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    """Category spending: this week vs last week."""
    today = date.today()
    this_week_start = today - timedelta(days=today.weekday())
    last_week_start = this_week_start - timedelta(days=7)
    last_week_end = this_week_start - timedelta(days=1)

    def week_totals(start: date, end: date) -> Dict[str, float]:
        start_dt = datetime.combine(start, datetime.min.time())
        end_dt = datetime.combine(end, datetime.max.time())
        rows = (
            db.query(Transaction)
            .filter(
                Transaction.date >= start_dt,
                Transaction.date <= end_dt,
                Transaction.amount > 0,
            )
            .all()
        )
        totals: Dict[str, float] = defaultdict(float)
        for t in rows:
            totals[t.category or "Other"] += float(t.amount)
        return totals

    this_week = week_totals(this_week_start, today)
    last_week = week_totals(last_week_start, last_week_end)

    all_categories = set(list(this_week.keys()) + list(last_week.keys()))
    result = []
    for cat in sorted(all_categories):
        current = round(this_week.get(cat, 0), 2)
        previous = round(last_week.get(cat, 0), 2)
        change = round(current - previous, 2)
        pct = round((change / previous * 100) if previous > 0 else 0, 1)
        result.append({
            "category": cat,
            "this_week": current,
            "last_week": previous,
            "change": change,
            "change_pct": pct,
        })

    result.sort(key=lambda x: abs(x["change"]), reverse=True)
    return result
