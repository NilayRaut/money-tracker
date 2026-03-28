# BOA-Tracker: Comprehensive Implementation Plan

## Project Overview

**Goal:** Build a spending accountability tool to stay under $1,200/month with real-time tracking, categorization, and alerts.

**Tech Stack:**
- Transaction Source: Plaid API (BofA OAuth)
- Backend: FastAPI (Python) - Railway
- Database: SQLite via SQLAlchemy - Railway
- Scheduler: APScheduler - Railway
- Categorization: Claude API - Railway
- Email Alerts: Resend (free tier) - Railway
- Frontend: Static HTML + JavaScript - Vercel
- Deployment: Hybrid (Vercel + Railway)

---

## Phase 0: Project Setup & Infrastructure

### 0.1 Initialize Project Structure
- [ ] Create project root directory: `boa-tracker/`
- [ ] Set up directory structure:
  ```
  boa-tracker/
  ├── backend/                    # Railway deployment
  │   ├── app/
  │   ├── data/
  │   ├── tests/
  │   └── scripts/
  ├── frontend/                   # Vercel deployment
  │   ├── public/
  │   ├── api/
  │   ├── styles/
  │   └── scripts/
  └── plans/
  ```
- [ ] Initialize Git repository
- [ ] Create `.gitignore` with:
  - `.env`
  - `*.pyc`
  - `__pycache__/`
  - `data/*.db`
  - `.venv/`
  - `*.log`
  - `node_modules/`
  - `.vercel/`

### 0.2 Environment Configuration
- [ ] Create `.env.example` with all required variables
- [ ] Document environment variable requirements
- [ ] Create `config.py` to load and validate environment variables

### 0.3 Dependency Management
- [ ] Create `requirements.txt` with:
  - FastAPI + uvicorn
  - SQLAlchemy
  - APScheduler
  - Plaid Python SDK
  - anthropic (Claude API)
  - resend (email)
  - python-dotenv
  - pydantic-settings
  - jinja2
  - aiosqlite
- [ ] Create `requirements-dev.txt` with:
  - pytest
  - pytest-asyncio
  - black
  - ruff
  - mypy

### 0.4 Railway Configuration
- [ ] Create `backend/railway.toml` configuration
- [ ] Set up volume mount for SQLite persistence
- [ ] Document Railway deployment steps

### 0.5 Vercel Configuration
- [ ] Create `frontend/vercel.json` configuration
- [ ] Create `frontend/package.json` with dependencies
- [ ] Set up API proxy routes for backend communication
- [ ] Document Vercel deployment steps

---

## Phase 1: Database Layer (Foundation)

### 1.1 Database Schema Design
- [ ] Create `app/db.py` with SQLAlchemy models:
  - `Transaction` model
  - `MerchantCache` model
  - `Budget` model
- [ ] Define indexes for performance:
  - `transactions.plaid_id` (unique)
  - `transactions.date`
  - `transactions.category`
  - `merchants_cache.raw_name`
  - `budgets.month`

### 1.2 Database Initialization
- [ ] Create database initialization function
- [ ] Implement `init_db()` to create tables
- [ ] Add database migration strategy (simple versioning)
- [ ] Create seed data for initial budget state

### 1.3 Database Utilities
- [ ] Implement session management (context manager)
- [ ] Create helper functions for common queries:
  - `get_transactions_by_date_range()`
  - `get_or_create_merchant()`
  - `update_budget()`
  - `get_monthly_budget()`
  - `get_weekly_takeout()`

### 1.4 Database Testing
- [ ] Create test database setup
- [ ] Write unit tests for CRUD operations
- [ ] Test deduplication logic (plaid_id uniqueness)
- [ ] Test budget calculation accuracy

---

## Phase 2: Plaid Integration (Transaction Source)

### 2.1 Plaid Client Setup
- [ ] Create `app/plaid_client.py`
- [ ] Initialize Plaid client with credentials
- [ ] Implement configuration validation
- [ ] Add error handling for Plaid API failures

### 2.2 Plaid Link Flow (OAuth)
- [ ] Create `/link/token` endpoint
- [ ] Implement `/link/public_token` exchange
- [ ] Store `access_token` in environment (not DB)
- [ ] Create Link frontend integration (simple HTML page)

### 2.3 Transaction Sync
- [ ] Implement `/sync` endpoint with:
  - Cursor-based incremental sync
  - Transaction deduplication
  - Error handling and retry logic
- [ ] Add sync status tracking
- [ ] Implement sync history logging

### 2.4 Webhook Handler
- [ ] Create `/webhook/plaid` endpoint
- [ ] Validate webhook signatures
- [ ] Handle `TRANSACTIONS` webhook type
- [ ] Trigger immediate sync on new transactions
- [ ] Add webhook verification endpoint

### 2.5 Background Sync Scheduler
- [ ] Configure APScheduler in FastAPI startup
- [ ] Add 6-hour recurring sync job
- [ ] Implement sync job error handling
- [ ] Add sync job logging

### 2.6 Plaid Testing
- [ ] Test Link flow with sandbox credentials
- [ ] Test transaction sync with mock data
- [ ] Test webhook handling
- [ ] Test background scheduler
- [ ] Test error recovery scenarios

---

## Phase 3: Transaction Categorization (Claude API)

### 3.1 Claude Client Setup
- [ ] Create `app/categorize.py`
- [ ] Initialize Anthropic client
- [ ] Design categorization prompt template
- [ ] Define category list and rules

### 3.2 Merchant Name Normalization
- [ ] Implement name cleaning function:
  - Remove transaction codes (`#4821`)
  - Remove location suffixes (`BOSTON`, `NYC`)
  - Standardize separators
  - Handle special characters
- [ ] Add tests for various merchant name formats

### 3.3 Batch Categorization
- [ ] Implement batch processing (25 merchants per call)
- [ ] Create merchant grouping logic
- [ ] Add progress tracking for batches
- [ ] Implement retry logic for API failures

### 3.4 Merchant Cache
- [ ] Implement cache lookup before API call
- [ ] Cache results after successful categorization
- [ ] Update `last_seen` timestamp on cache hits
- [ ] Add cache invalidation strategy (optional)

### 3.5 Categorization Pipeline
- [ ] Integrate categorization into sync flow
- [ ] Categorize new transactions during sync
- [ ] Handle uncategorized transactions gracefully
- [ ] Add manual override capability (future)

### 3.6 Categorization Testing
- [ ] Test name normalization with real examples
- [ ] Test batch processing efficiency
- [ ] Test cache hit/miss scenarios
- [ ] Test API rate limiting handling
- [ ] Test edge cases (new merchants, ambiguous names)

---

## Phase 4: Dashboard UI (Frontend)

### 4.1 Dashboard Framework (Vercel)
- [ ] Create `frontend/public/index.html` with dashboard structure
- [ ] Create `frontend/styles/dashboard.css` for styling
- [ ] Create `frontend/scripts/dashboard.js` for interactivity
- [ ] Set up responsive design foundation
- [ ] Configure API calls to backend

### 4.2 Header Bar
- [ ] Implement month-to-date spending display
- [ ] Create progress bar component (red at 80%)
- [ ] Calculate days left in month
- [ ] Project end-of-month spend
- [ ] Display part-time income

### 4.3 Panel 1: Takeout Radar
- [ ] Calculate weekly takeout total
- [ ] Implement weekly limit progress bar
- [ ] Create takeout transaction list
- [ ] Add red warning at 80% threshold
- [ ] Include date, merchant, amount for each order

### 4.4 Panel 2: Monthly Burn vs Income
- [ ] Calculate total spent vs income
- [ ] Display net amount (red/green)
- [ ] Implement overspend projection
- [ ] Add visual indicators for trends

### 4.5 Panel 3: Subscription Detective
- [ ] Implement recurring charge detection algorithm
- [ ] Group by merchant + similar amount
- [ ] Calculate months detected
- [ ] Identify unused subscriptions (heuristic)
- [ ] Display subscription list with metadata

### 4.6 Panel 4: Week-over-Week Comparison
- [ ] Calculate current week vs last week spending
- [ ] Break down by category
- [ ] Identify biggest mover
- [ ] Create sparkline visualization (last 4 weeks)
- [ ] Display percentage changes

### 4.7 Full Transaction Table
- [ ] Create transaction table with all fields
- [ ] Implement category filter
- [ ] Add merchant search functionality
- [ ] Sort by date/amount/merchant
- [ ] Pagination for large datasets

### 4.8 Dashboard API Integration
- [ ] Create `frontend/scripts/dashboard.js` with API calls:
  - Fetch transactions from backend
  - Fetch budget data from backend
  - Fetch takeout data from backend
  - Fetch subscriptions from backend
  - Fetch week-over-week data from backend
- [ ] Implement error handling for API failures
- [ ] Add loading states and refresh functionality

### 4.9 Dashboard Testing
- [ ] Test all dashboard routes
- [ ] Verify calculations accuracy
- [ ] Test filtering and search
- [ ] Test responsive design
- [ ] Performance testing with large datasets

---

## Phase 5: Alert Engine (Notifications)

### 5.1 Email Setup
- [ ] Create `app/alerts.py`
- [ ] Initialize Resend client
- [ ] Design email templates (plain text)
- [ ] Implement email sending function with error handling

### 5.2 Real-Time Budget Alerts
- [ ] Implement monthly budget threshold check (80% of $1,200)
- [ ] Implement weekly takeout threshold check (80% of $80)
- [ ] Implement large transaction alert (> $100 in Shopping/Takeout)
- [ ] Add alert deduplication (don't spam)
- [ ] Create alert history tracking

### 5.3 Weekly Digest
- [ ] Create `app/digest.py`
- [ ] Implement digest data aggregation
- [ ] Calculate week-over-week changes
- [ ] Identify biggest spending changes
- [ ] Generate actionable insights
- [ ] Format digest email template

### 5.4 Alert Triggers
- [ ] Hook alerts into sync process
- [ ] Add alert check after each transaction sync
- [ ] Implement APScheduler for weekly digest (Sunday 9am)
- [ ] Add manual trigger endpoint for testing

### 5.5 Alert Configuration
- [ ] Make thresholds configurable via `.env`
- [ ] Add alert enable/disable flags
- [ ] Implement alert frequency limits
- [ ] Add test mode for development

### 5.6 Alert Testing
- [ ] Test email delivery with Resend
- [ ] Test all alert triggers
- [ ] Test alert deduplication
- [ ] Test weekly digest generation
- [ ] Test scheduler timing

---

## Phase 6: Main Application Integration

### 6.1 FastAPI Application (Backend)
- [ ] Create `backend/app/main.py`
- [ ] Set up FastAPI app with CORS (allow Vercel domain)
- [ ] Register all routers:
  - API routes (for frontend)
  - Plaid routes
  - Webhook routes
- [ ] Add middleware for request logging
- [ ] Configure exception handlers
- [ ] Add CORS middleware for Vercel frontend

### 6.2 Startup/Shutdown Events
- [ ] Implement `@app.on_event("startup")`:
  - Initialize database
  - Start APScheduler
  - Validate configuration
  - Run initial sync (optional)
- [ ] Implement `@app.on_event("shutdown")`:
  - Stop APScheduler
  - Close database connections
  - Log shutdown

### 6.3 Configuration Management
- [ ] Create `app/config.py` with Pydantic settings
- [ ] Validate all environment variables
- [ ] Provide sensible defaults where safe
- [ ] Add configuration documentation

### 6.4 Logging Setup
- [ ] Configure structured logging
- [ ] Set up log rotation
- [ ] Add request/response logging (development)
- [ ] Implement error tracking

### 6.5 Health Checks
- [ ] Create `/health` endpoint
- [ ] Check database connectivity
- [ ] Check external API status (Plaid, Claude, Resend)
- [ ] Return service status

### 6.6 Integration Testing
- [ ] Test full application startup
- [ ] Test graceful shutdown
- [ ] Test all routes end-to-end
- [ ] Test scheduler integration
- [ ] Test error recovery

---

## Phase 7: Deployment (Hybrid: Vercel + Railway)

### 7.1 Railway Backend Deployment
- [ ] Create Railway account and project
- [ ] Connect GitHub repository (backend folder)
- [ ] Configure build settings (Python)
- [ ] Set up volume mount for `data/` directory

### 7.2 Railway Environment Variables
- [ ] Add all required environment variables to Railway
- [ ] Document variable sources:
  - Plaid: Create account, get credentials
  - Anthropic: Create account, get API key
  - Resend: Create account, get API key
- [ ] Set up secrets management
- [ ] Test environment variable loading

### 7.3 Railway Deployment Configuration
- [ ] Configure `backend/railway.toml`:
  - Build command
  - Start command
  - Health check path
  - Port configuration
- [ ] Set up automatic deployments
- [ ] Configure logging in Railway

### 7.4 Railway Database Persistence
- [ ] Verify volume mount configuration
- [ ] Test database persistence across deployments
- [ ] Set up backup strategy (manual export)
- [ ] Document recovery procedure

### 7.5 Vercel Frontend Deployment
- [ ] Create Vercel account and project
- [ ] Connect GitHub repository (frontend folder)
- [ ] Configure build settings (static site)
- [ ] Set up environment variables:
  - `BACKEND_URL`: Railway backend URL
- [ ] Configure custom domain (optional)

### 7.6 Vercel API Proxy Routes
- [ ] Create `frontend/api/sync.js` - Proxy to backend `/sync`
- [ ] Create `frontend/api/webhook.js` - Proxy to backend `/webhook/plaid`
- [ ] Create `frontend/api/transactions.js` - Proxy to backend `/api/transactions`
- [ ] Create `frontend/api/budget.js` - Proxy to backend `/api/budget`
- [ ] Create `frontend/api/takeout.js` - Proxy to backend `/api/takeout`
- [ ] Create `frontend/api/subscriptions.js` - Proxy to backend `/api/subscriptions`
- [ ] Create `frontend/api/week-over-week.js` - Proxy to backend `/api/week-over-week`

### 7.7 Vercel Configuration
- [ ] Configure `frontend/vercel.json`:
  - Build settings
  - API routes configuration
  - Headers (CORS)
- [ ] Set up automatic deployments
- [ ] Configure custom domain (optional)

### 7.8 Cross-Origin Configuration
- [ ] Configure CORS on Railway backend to allow Vercel domain
- [ ] Test API calls from Vercel to Railway
- [ ] Verify webhook proxy from Vercel to Railway

### 7.9 Deployment Testing
- [ ] Test Railway backend deployment
- [ ] Test Vercel frontend deployment
- [ ] Test API communication between Vercel and Railway
- [ ] Test Plaid Link flow
- [ ] Test transaction sync
- [ ] Test email alerts
- [ ] Test weekly digest scheduler
- [ ] Test database persistence
- [ ] Test webhook proxy

---

## Phase 8: Testing & Quality Assurance

### 8.1 Unit Tests
- [ ] Database models and utilities
- [ ] Plaid client functions
- [ ] Categorization logic
- [ ] Alert conditions
- [ ] Dashboard calculations

### 8.2 Integration Tests
- [ ] Full sync pipeline
- [ ] Webhook handling
- [ ] Alert triggering
- [ ] Email sending
- [ ] Dashboard data flow

### 8.3 End-to-End Tests
- [ ] User authentication flow
- [ ] Transaction sync to dashboard
- [ ] Alert firing and delivery
- [ ] Weekly digest generation
- [ ] Error recovery scenarios

### 8.4 Performance Testing
- [ ] Large dataset handling (1000+ transactions)
- [ ] Concurrent sync operations
- [ ] Dashboard load times
- [ ] API response times
- [ ] Memory usage monitoring

### 8.5 Security Testing
- [ ] Environment variable protection
- [ ] API key handling
- [ ] Input validation
- [ ] SQL injection prevention
- [ ] XSS prevention in dashboard

### 8.6 Error Handling Testing
- [ ] Plaid API failures
- [ ] Claude API failures
- [ ] Resend API failures
- [ ] Database connection failures
- [ ] Network timeouts

---

## Phase 9: Documentation & Handoff

### 9.1 User Documentation
- [ ] Create `README.md` with:
  - Project overview
  - Features list
  - Quick start guide
  - Configuration instructions
  - Deployment guide
- [ ] Create `SETUP.md` with detailed setup steps
- [ ] Create `USAGE.md` with dashboard guide
- [ ] Create `TROUBLESHOOTING.md` with common issues

### 9.2 Developer Documentation
- [ ] Create `ARCHITECTURE.md` with system design
- [ ] Create `API.md` with endpoint documentation
- [ ] Create `DATABASE.md` with schema documentation
- [ ] Create `CONTRIBUTING.md` with contribution guidelines

### 9.3 Configuration Documentation
- [ ] Document all environment variables
- [ ] Provide `.env.example` with descriptions
- [ ] Document Railway setup steps
- [ ] Document API credential acquisition

### 9.4 Operational Documentation
- [ ] Create monitoring guide
- [ ] Create backup/restore procedures
- [ ] Create update/upgrade procedures
- [ ] Create disaster recovery plan

---

## Phase 10: Monitoring & Maintenance

### 10.1 Application Monitoring
- [ ] Set up Railway logging
- [ ] Configure error tracking
- [ ] Monitor API rate limits
- [ ] Track database size
- [ ] Monitor email delivery rates

### 10.2 Health Monitoring
- [ ] Set up uptime monitoring (UptimeRobot or similar)
- [ ] Configure alert on downtime
- [ ] Monitor scheduler execution
- [ ] Track sync success rate

### 10.3 Maintenance Tasks
- [ ] Regular database cleanup (old logs)
- [ ] Review and update categorization prompts
- [ ] Monitor and adjust alert thresholds
- [ ] Update dependencies regularly
- [ ] Review and optimize queries

### 10.4 Backup Strategy
- [ ] Automated database exports (weekly)
- [ ] Store backups externally
- [ ] Test restore procedure
- [ ] Document backup retention policy

---

## Task Dependencies

### Critical Path
```
Phase 0 (Setup) → Phase 1 (DB) → Phase 2 (Plaid) → Phase 3 (Categorize) →
Phase 4 (Dashboard) → Phase 5 (Alerts) → Phase 6 (Integration) →
Phase 7 (Deployment) → Phase 8 (Testing) → Phase 9 (Docs) → Phase 10 (Monitoring)
```

### Parallel Work Opportunities
- Phase 4 (Dashboard) can start after Phase 1 (DB) with mock data
- Phase 5 (Alerts) can start after Phase 1 (DB) with mock data
- Phase 9 (Documentation) can start in parallel with development

### External Dependencies
- Plaid account and credentials
- Anthropic API key
- Resend API key
- Railway account (backend)
- Vercel account (frontend)

---

## Risk Mitigation

### Technical Risks
1. **Plaid API Rate Limits**
   - Mitigation: Implement exponential backoff, cache aggressively
2. **Claude API Costs**
   - Mitigation: Batch requests, cache merchant categories, monitor usage
3. **SQLite Performance**
   - Mitigation: Add indexes, optimize queries, consider migration if needed
4. **Railway Free Tier Limits**
   - Mitigation: Optimize resource usage, monitor usage, have upgrade plan
5. **Cross-Origin Issues**
   - Mitigation: Proper CORS configuration, test API communication thoroughly
6. **Webhook Proxy Latency**
   - Mitigation: Monitor webhook delivery times, implement retry logic

### Operational Risks
1. **Data Loss**
   - Mitigation: Regular backups, volume persistence, test recovery
2. **Missed Alerts**
   - Mitigation: Monitor scheduler, add alert on alert failure, manual trigger
3. **Categorization Errors**
   - Mitigation: Manual override capability, feedback loop, periodic review

---

## Success Criteria

### Functional Requirements
- [ ] Successfully sync transactions from BofA via Plaid
- [ ] Accurately categorize 90%+ of transactions automatically
- [ ] Dashboard displays all 4 panels correctly
- [ ] Alerts fire at correct thresholds
- [ ] Weekly digest sends every Sunday 9am
- [ ] Application runs reliably on Railway + Vercel free tiers
- [ ] Frontend loads quickly via Vercel CDN
- [ ] API communication works seamlessly between services

### Non-Functional Requirements
- [ ] Dashboard loads in < 2 seconds
- [ ] Sync completes in < 30 seconds for typical month
- [ ] 99%+ uptime on Railway + Vercel
- [ ] API response time < 500ms
- [ ] All sensitive data properly secured
- [ ] Clear documentation for setup and usage

---

## Timeline Phases (Not Time Estimates)

### Phase 0-1: Foundation (Setup + Database)
- Project initialization
- Database schema and utilities
- Testing infrastructure

### Phase 2-3: Data Pipeline (Plaid + Categorization)
- Transaction sync
- Merchant categorization
- Webhook handling

### Phase 4-5: User Interface (Dashboard + Alerts)
- Dashboard development
- Alert engine
- Email integration

### Phase 6-7: Integration & Deployment
- Application integration
- Railway backend deployment
- Vercel frontend deployment
- Cross-service communication
- Production testing

### Phase 8-10: Quality & Operations
- Comprehensive testing
- Documentation
- Monitoring setup

---

## Notes & Considerations

1. **Security First**: Never store credentials in code or database
2. **Privacy**: Only send merchant names to Claude, never amounts or account data
3. **Simplicity**: Keep architecture simple to stay within free tier limits
4. **Reliability**: Implement robust error handling and retry logic
5. **Observability**: Add logging and monitoring from the start
6. **Testing**: Test each module independently before integration
7. **Documentation**: Document as you build, not as an afterthought

---

## Next Steps

1. Review this implementation plan
2. Adjust phases or tasks based on feedback
3. Begin with Phase 0: Project Setup & Infrastructure
4. Track progress in memory bank after each session
5. Update plan as requirements evolve
