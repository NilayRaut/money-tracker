# BOA-Tracker: Memory Bank

**Project:** Spending accountability tool for Bank of America transactions
**Goal:** Stay under $1,200/month with real-time tracking and alerts
**Last Updated:** 2026-03-27
**Current Phase:** Planning Complete - Ready to Start Implementation
**Architecture:** Hybrid (Vercel Frontend + Railway Backend)

---

## Project Context

### Mission Statement
Build a personal finance tracker that monitors Bank of America transactions via Plaid, categorizes spending using Claude AI, and provides real-time alerts and a dashboard to stay within a $1,200 monthly budget.

### Core Requirements
- Monthly budget: $1,200
- Weekly takeout limit: $80
- Alert threshold: 80% of any limit
- Real-time sync via Plaid webhooks
- AI-powered categorization (Claude)
- Weekly digest emails (Sunday 9am)
- 4-panel dashboard with insights

### Technology Stack
- **Frontend:** Static HTML + JavaScript - Vercel
- **Backend:** FastAPI (Python) - Railway
- **Database:** SQLite via SQLAlchemy - Railway
- **Transaction Source:** Plaid API (BofA OAuth)
- **AI Categorization:** Claude API (Anthropic)
- **Email:** Resend API
- **Scheduler:** APScheduler
- **Deployment:** Hybrid (Vercel + Railway)

---

## Architecture Overview

### System Components
```
┌─────────────────┐         ┌─────────────────┐
│   Vercel        │         │   Railway       │
│                 │         │                 │
│  Dashboard HTML │         │  FastAPI        │
│  (static)       │         │  Backend        │
│                 │         │                 │
│  API Routes     │◀───────▶│  SQLite DB      │
│  (fetch data)   │         │  (volume mount) │
│                 │         │                 │
│  Webhook Proxy  │────────▶│  APScheduler    │
└─────────────────┘         └─────────────────┘
         │                           │
         │                           │
         └───────────────────────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
   ┌─────▼─────┐         ┌──────▼──────┐
   │   Plaid   │         │   Claude    │
   │   API     │         │    API      │
   └───────────┘         └─────────────┘
                                 │
                          ┌──────▼──────┐
                          │   Resend    │
                          │    API      │
                          └─────────────┘
```

### Data Flow
1. **Transaction Sync:** Plaid → Railway (FastAPI) → SQLite
2. **Categorization:** SQLite (new merchants) → Claude → SQLite (cache)
3. **Dashboard:** SQLite → Railway (FastAPI) → Vercel (API proxy) → Frontend (HTML/JS)
4. **Alerts:** SQLite (budget checks) → Railway (FastAPI) → Resend → Email
5. **Digest:** APScheduler → SQLite (weekly data) → Resend → Email
6. **Webhooks:** Plaid → Vercel (proxy) → Railway (FastAPI)

---

## Database Schema

### Tables

#### `transactions`
```sql
- id: INTEGER PRIMARY KEY
- plaid_id: VARCHAR UNIQUE (dedup key)
- date: DATE
- description: VARCHAR
- merchant_name: VARCHAR
- amount: DECIMAL (positive = expense, negative = income)
- category: VARCHAR
- section: VARCHAR
- is_recurring: BOOLEAN
- imported_at: TIMESTAMP
```

#### `merchants_cache`
```sql
- raw_name: VARCHAR PRIMARY KEY
- clean_name: VARCHAR
- category: VARCHAR
- last_seen: TIMESTAMP
```

#### `budgets`
```sql
- month: VARCHAR PRIMARY KEY (YYYY-MM)
- total_spent: DECIMAL
- food_spent: DECIMAL
- income: DECIMAL
- updated_at: TIMESTAMP
```

### Key Design Decisions
- **Deduplication:** Uses Plaid's `plaid_id` as unique identifier
- **Amount Convention:** Positive = expense, negative = income
- **Categorization:** Merchant-based caching to minimize Claude API calls
- **Budget Tracking:** Monthly aggregation recalculated on every sync

---

## Categorization System

### Categories
- Takeout/Delivery
- Groceries
- Transport
- Subscriptions
- Health
- Utilities
- Rent
- Income
- ATM
- Shopping
- Other

### Categorization Pipeline
1. **Extract merchant name** from transaction description
2. **Clean merchant name:** Remove noise (codes, locations, special chars)
3. **Check cache:** If merchant exists, use cached category
4. **Batch new merchants:** Group up to 25 uncategorized merchants
5. **Call Claude API:** Send only merchant names (no amounts/dates)
6. **Cache results:** Store in `merchants_cache` table
7. **Update transactions:** Apply categories to transactions

### Privacy Commitment
- Never send transaction amounts to Claude
- Never send dates or account information
- Only send merchant names for categorization

---

## Alert System

### Real-Time Alerts (triggered on every sync)
- **Monthly budget alert:** At $960 (80% of $1,200)
- **Weekly takeout alert:** At $64 (80% of $80)
- **Large transaction alert:** > $100 in Shopping or Takeout

### Weekly Digest (Sunday 9am)
- Total spent vs last week
- Takeout spending with warning
- Category breakdown
- Biggest spending change
- Actionable insights
- Month-end projection

### Alert Deduplication
- Track sent alerts to prevent spamming
- Only send each alert type once per threshold crossing
- Reset alerts on new month/week

---

## Dashboard Panels

### Panel 1: Takeout Radar
- Current week's takeout spending
- Progress bar vs $80 limit
- List of all takeout orders (date, merchant, amount)
- Red warning at 80% threshold

### Panel 2: Monthly Burn vs Income
- Total spent vs income this month
- Net amount (red/green)
- Overspend projection
- Days left in month

### Panel 3: Subscription Detective
- Recurring charges grouped by merchant
- Amount, last charged, months detected
- Flags for potentially unused subscriptions

### Panel 4: Week-over-Week
- Current week vs last week by category
- Biggest mover with percentage change
- Sparkline for last 4 weeks per category

---

## Environment Variables

### Required Variables
```
PLAID_CLIENT_ID          # From Plaid dashboard
PLAID_SECRET              # From Plaid dashboard
PLAID_ACCESS_TOKEN        # From Plaid Link flow (stored in .env)
ANTHROPIC_API_KEY         # From Anthropic console
RESEND_API_KEY            # From Resend dashboard
ALERT_EMAIL               # Your email for alerts
MONTHLY_BUDGET=1200       # Monthly spending limit
FOOD_WEEKLY_LIMIT=80      # Weekly takeout limit
WARN_THRESHOLD=0.80       # Alert threshold percentage
```

### Security Notes
- Never commit `.env` to version control
- Store `PLAID_ACCESS_TOKEN` in `.env`, not database
- Use Railway's environment variables for production
- Rotate API keys regularly

---

## Implementation Status

### Phase 0: Project Setup & Infrastructure
- [ ] Initialize project structure
- [ ] Create `.gitignore`
- [ ] Set up `.env.example`
- [ ] Create `requirements.txt`
- [ ] Configure `railway.toml`

### Phase 1: Database Layer
- [ ] Create SQLAlchemy models
- [ ] Implement database initialization
- [ ] Add database utilities
- [ ] Write database tests

### Phase 2: Plaid Integration
- [ ] Set up Plaid client
- [ ] Implement Link flow (OAuth)
- [ ] Create transaction sync
- [ ] Handle webhooks
- [ ] Configure background scheduler
- [ ] Write Plaid tests

### Phase 3: Categorization
- [ ] Set up Claude client
- [ ] Implement merchant name normalization
- [ ] Create batch categorization
- [ ] Implement merchant cache
- [ ] Integrate into sync flow
- [ ] Write categorization tests

### Phase 4: Dashboard
- [ ] Set up Jinja2 framework
- [ ] Build header bar
- [ ] Build Panel 1: Takeout Radar
- [ ] Build Panel 2: Monthly Burn vs Income
- [ ] Build Panel 3: Subscription Detective
- [ ] Build Panel 4: Week-over-Week
- [ ] Build full transaction table
- [ ] Create API endpoints
- [ ] Write dashboard tests

### Phase 5: Alert Engine
- [ ] Set up Resend client
- [ ] Implement real-time alerts
- [ ] Create weekly digest
- [ ] Configure alert triggers
- [ ] Write alert tests

### Phase 6: Application Integration
- [ ] Create FastAPI app
- [ ] Register all routers
- [ ] Implement startup/shutdown events
- [ ] Configure logging
- [ ] Add health checks
- [ ] Write integration tests

### Phase 7: Deployment
- [ ] Set up Railway project
- [ ] Configure environment variables
- [ ] Deploy application
- [ ] Set up database persistence
- [ ] Configure domain/SSL
- [ ] Test deployment

### Phase 8: Testing & QA
- [ ] Write unit tests
- [ ] Write integration tests
- [ ] Write end-to-end tests
- [ ] Performance testing
- [ ] Security testing
- [ ] Error handling testing

### Phase 9: Documentation
- [ ] Create README.md
- [ ] Create SETUP.md
- [ ] Create USAGE.md
- [ ] Create TROUBLESHOOTING.md
- [ ] Create ARCHITECTURE.md
- [ ] Create API.md
- [ ] Create DATABASE.md

### Phase 10: Monitoring & Maintenance
- [ ] Set up application monitoring
- [ ] Configure health monitoring
- [ ] Define maintenance tasks
- [ ] Set up backup strategy

---

## Session History

### Session 1: 2026-03-27
**Mode:** Architect
**Activities:**
- Analyzed project requirements
- Created comprehensive implementation plan (10 phases, 100+ tasks)
- Created memory bank for tracking context
- Defined architecture and data flow
- Documented database schema
- Outlined categorization system
- Specified alert system
- Designed dashboard panels
- Listed environment variables
- Created implementation status tracker
- **Updated architecture to hybrid (Vercel + Railway)**

**Decisions Made:**
- Use SQLite for simplicity and free tier compatibility
- Cache merchant categories to minimize Claude API costs
- Deduplicate transactions using Plaid's `plaid_id`
- Store amounts as positive (expense) or negative (income)
- Alert at 80% threshold for all limits
- Weekly digest scheduled for Sunday 9am
- **Use hybrid deployment: Vercel for frontend, Railway for backend**
- **Vercel provides CDN performance and global distribution**
- **Railway provides always-on backend with SQLite persistence**

**Next Steps:**
- Review updated implementation plan with user
- Get approval to proceed with Phase 0
- Begin project setup and infrastructure
- Set up both Vercel and Railway accounts

**Files Created:**
- `plans/implementation-plan.md` - Comprehensive 10-phase implementation plan (updated for hybrid)
- `plans/memory-bank.md` - This file (updated for hybrid)

---

## Key Decisions & Rationale

### Deployment Architecture: Hybrid (Vercel + Railway)
**Decision:** Use Vercel for frontend, Railway for backend
**Rationale:**
- **Vercel advantages:** Global CDN, fast deployments, excellent developer experience
- **Railway advantages:** Always-on process, SQLite volume mounts, reliable scheduler
- **Best of both worlds:** Vercel's performance + Railway's persistence
- **Cost-effective:** Both have generous free tiers
- **Scalable:** Can scale each service independently
- **Separation of concerns:** Frontend and backend are independent

### Database Choice: SQLite
**Decision:** Use SQLite instead of PostgreSQL
**Rationale:**
- Free tier compatible (no separate database service needed)
- Sufficient for single-user application
- Easy to backup and migrate
- Railway supports SQLite with volume mounts
- Works perfectly with always-on backend

### Categorization: Claude API
**Decision:** Use Claude API for merchant categorization
**Rationale:**
- High accuracy for merchant name understanding
- Batch processing reduces cost
- Caching minimizes API calls
- Privacy-focused (only merchant names sent)

### Deployment: Railway (Backend)
**Decision:** Deploy backend on Railway free tier
**Rationale:**
- Always-on process (needed for APScheduler)
- Volume mount support for SQLite persistence
- Simple deployment workflow
- Built-in SSL and domain
- Good Python support

### Deployment: Vercel (Frontend)
**Decision:** Deploy frontend on Vercel free tier
**Rationale:**
- Global CDN for fast dashboard loading worldwide
- Excellent static site support
- Fast deployments
- API proxy routes for backend communication
- Generous free tier
- Great developer experience

### Scheduler: APScheduler
**Decision:** Use APScheduler built into FastAPI process
**Rationale:**
- No separate worker process needed
- Stays within free tier limits
- Simple configuration
- Reliable for weekly digest

### Email: Resend
**Decision:** Use Resend for email alerts
**Rationale:**
- Generous free tier
- Simple API
- Reliable delivery
- Good documentation

---

## Known Issues & Risks

### Technical Risks
1. **Plaid API Rate Limits**
   - Risk: Exceeding rate limits during sync
   - Mitigation: Implement exponential backoff, cache aggressively

2. **Claude API Costs**
   - Risk: High costs with many new merchants
   - Mitigation: Batch requests, cache categories, monitor usage

3. **SQLite Performance**
   - Risk: Slow queries with large datasets
   - Mitigation: Add indexes, optimize queries, monitor performance

4. **Railway Free Tier Limits**
   - Risk: Hitting resource limits
   - Mitigation: Optimize resource usage, monitor usage, have upgrade plan

### Operational Risks
1. **Data Loss**
   - Risk: Database corruption or loss
   - Mitigation: Regular backups, volume persistence, test recovery

2. **Missed Alerts**
   - Risk: Scheduler failure or email delivery issues
   - Mitigation: Monitor scheduler, add alert on alert failure, manual trigger

3. **Categorization Errors**
   - Risk: Incorrect categories affecting budget tracking
   - Mitigation: Manual override capability, feedback loop, periodic review

---

## Questions & Open Items

### Questions for User
1. Do you want to proceed with the implementation plan as outlined?
2. Are there any phases or tasks you'd like to adjust?
3. Do you have Plaid, Anthropic, and Resend accounts already?
4. What's your preferred timeline for implementation?
5. Any specific features you want to prioritize?

### Open Items
- [ ] Acquire Plaid credentials (client_id, secret)
- [ ] Acquire Anthropic API key
- [ ] Acquire Resend API key
- [ ] Set up Railway account
- [ ] Configure custom domain (optional)

---

## Code Style & Standards

### Python Code Style
- Follow PEP 8 guidelines
- Use type hints for function signatures
- Write docstrings for all public functions
- Use f-strings for string formatting
- Prefer context managers for resource management

### Database Naming
- Table names: snake_case, plural (e.g., `transactions`)
- Column names: snake_case
- Primary keys: `id` for auto-increment
- Foreign keys: `{table}_id` format

### API Design
- RESTful endpoints
- Use appropriate HTTP methods (GET, POST, PUT, DELETE)
- Return JSON responses
- Include error messages in response body
- Use HTTP status codes correctly

### Testing
- Unit tests for individual functions
- Integration tests for modules
- End-to-end tests for critical paths
- Mock external API calls in tests
- Aim for 80%+ code coverage

---

## Performance Targets

### Response Times
- Dashboard load: < 2 seconds
- API endpoints: < 500ms
- Transaction sync: < 30 seconds for typical month
- Categorization batch: < 10 seconds for 25 merchants

### Resource Usage
- Memory: < 512MB (Railway free tier limit)
- CPU: Minimal (mostly idle between syncs)
- Database size: < 100MB for 1 year of transactions
- API calls: Minimize through caching

### Reliability
- Uptime: 99%+ (Railway provides this)
- Sync success rate: 95%+
- Email delivery rate: 95%+
- Data accuracy: 99%+

---

## Future Enhancements (Out of Scope for MVP)

### Potential Features
1. Manual transaction categorization override
2. Budget adjustment by category
3. Multiple accounts support
4. Export data to CSV/PDF
5. Mobile-responsive dashboard
6. Historical trend analysis
7. Savings goals tracking
8. Bill payment reminders
9. Receipt attachment support
10. Multi-user support (family sharing)

### Technical Improvements
1. Migrate to PostgreSQL if needed
2. Add Redis for caching
3. Implement webhook retry queue
4. Add comprehensive analytics
5. Create mobile app companion
6. Implement data visualization library
7. Add machine learning for spending patterns

---

## Quick Reference

### File Structure
```
boa-tracker/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Configuration management
│   ├── db.py                # Database models and utilities
│   ├── plaid_client.py      # Plaid integration
│   ├── categorize.py        # Claude categorization
│   ├── alerts.py            # Alert engine
│   ├── digest.py            # Weekly digest
│   └── dashboard.py         # Dashboard routes
├── templates/
│   └── index.html           # Single-page dashboard
├── data/
│   └── tracker.db           # SQLite database
├── plans/
│   ├── implementation-plan.md
│   └── memory-bank.md
├── tests/
├── scripts/
├── requirements.txt
├── railway.toml
├── .env.example
└── README.md
```

### Key Commands
```bash
# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload

# Run tests
pytest

# Initialize database
python -m app.db init

# Sync transactions (manual)
curl http://localhost:8000/sync
```

### Important Endpoints

**Railway Backend:**
- `GET /health` - Health check
- `POST /sync` - Manual transaction sync
- `POST /webhook/plaid` - Plaid webhook
- `GET /api/transactions` - Transaction data (JSON)
- `GET /api/budget` - Budget data (JSON)
- `GET /api/takeout` - Takeout data (JSON)
- `GET /api/subscriptions` - Subscriptions data (JSON)
- `GET /api/week-over-week` - Week-over-week data (JSON)

**Vercel Frontend:**
- `GET /` - Dashboard (static HTML)
- `POST /api/sync` - Proxy to backend /sync
- `POST /api/webhook` - Proxy to backend /webhook/plaid
- `GET /api/transactions` - Proxy to backend /api/transactions
- `GET /api/budget` - Proxy to backend /api/budget
- `GET /api/takeout` - Proxy to backend /api/takeout
- `GET /api/subscriptions` - Proxy to backend /api/subscriptions
- `GET /api/week-over-week` - Proxy to backend /api/week-over-week

---

## Notes for Next Session

1. Start with Phase 0: Project Setup & Infrastructure
2. Create directory structure (backend/ and frontend/)
3. Set up virtual environment for backend
4. Install backend dependencies
5. Set up Vercel project for frontend
6. Create initial configuration files (railway.toml, vercel.json, package.json)
7. Set up Git repository
8. Begin Phase 1: Database Layer
9. Remember: Backend goes to Railway, Frontend goes to Vercel
10. Configure CORS on backend to allow Vercel frontend

---

**End of Memory Bank**
