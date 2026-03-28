# BOA-Tracker AI Context Rules

## Purpose
This file provides instructions for AI assistants working on the BOA-Tracker project. It ensures continuity across different AI sessions and maintains accurate project context.

---

## MANDATORY: Read Context First

### Before Starting Any Work
1. **ALWAYS** read [`implementation-plan.md`](implementation-plan.md) first
2. **ALWAYS** read [`memory-bank.md`](memory-bank.md) second
3. **ALWAYS** check the current implementation status in the memory bank
4. **ALWAYS** review the "Session History" section to understand what was done previously
5. **ALWAYS** check the "Notes for Next Session" section for specific instructions

### Why This Is Critical
- The implementation plan contains the complete roadmap with 10 phases and 100+ tasks
- The memory bank tracks all decisions, architecture, and progress
- Reading these first prevents duplicate work and ensures consistency
- The memory bank is updated after EVERY session to maintain continuity

---

## Project Overview

### Goal
Build a spending accountability tool to stay under $1,200/month with real-time tracking, categorization, and alerts.

### Architecture: Hybrid (Vercel + Railway)
- **Frontend:** Static HTML + JavaScript deployed on Vercel
- **Backend:** FastAPI (Python) deployed on Railway
- **Database:** SQLite via SQLAlchemy (Railway volume mount)
- **Transaction Source:** Plaid API (BofA OAuth)
- **AI Categorization:** Claude API (Anthropic)
- **Email:** Resend API
- **Scheduler:** APScheduler (Railway)

### Key Features
1. Real-time transaction sync from Bank of America via Plaid
2. AI-powered merchant categorization (Claude)
3. 4-panel dashboard with insights
4. Real-time budget alerts (80% threshold)
5. Weekly digest emails (Sunday 9am)
6. Subscription detection and tracking

---

## Project Structure

```
boa-tracker/
├── backend/                    # Railway deployment
│   ├── app/
│   │   ├── main.py            # FastAPI app entry point
│   │   ├── config.py          # Configuration management
│   │   ├── db.py              # Database models and utilities
│   │   ├── plaid_client.py    # Plaid integration
│   │   ├── categorize.py      # Claude categorization
│   │   ├── alerts.py          # Alert engine
│   │   ├── digest.py          # Weekly digest
│   │   └── api.py             # API endpoints for frontend
│   ├── data/
│   │   └── tracker.db         # SQLite database
│   ├── tests/
│   ├── scripts/
│   ├── requirements.txt
│   ├── railway.toml
│   └── .env.example
├── frontend/                   # Vercel deployment
│   ├── public/
│   │   └── index.html         # Single-page dashboard
│   ├── api/
│   │   ├── sync.js            # Proxy to backend /sync
│   │   ├── webhook.js         # Proxy to backend /webhook/plaid
│   │   ├── transactions.js    # Proxy to backend /api/transactions
│   │   ├── budget.js          # Proxy to backend /api/budget
│   │   ├── takeout.js         # Proxy to backend /api/takeout
│   │   ├── subscriptions.js   # Proxy to backend /api/subscriptions
│   │   └── week-over-week.js  # Proxy to backend /api/week-over-week
│   ├── styles/
│   │   └── dashboard.css      # Dashboard styling
│   ├── scripts/
│   │   └── dashboard.js       # Dashboard JavaScript
│   ├── vercel.json
│   └── package.json
├── plans/
│   ├── implementation-plan.md  # Comprehensive 10-phase plan
│   ├── memory-bank.md         # Context and progress tracker
│   └── ai-context-rules.md    # This file
```

---

## Working with the Implementation Plan

### How to Use the Plan
1. **Read the plan** before starting any work
2. **Identify the current phase** from the memory bank
3. **Check off completed tasks** as you work
4. **Update task status** in the memory bank after each session
5. **Follow the critical path** unless user requests otherwise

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

---

## Working with the Memory Bank

### What the Memory Bank Contains
- **Project Context:** Goals, architecture, tech stack
- **Database Schema:** Complete table definitions
- **Categorization System:** Categories, pipeline, privacy commitments
- **Alert System:** Real-time alerts, weekly digest, deduplication
- **Dashboard Panels:** All 4 panels with features
- **Environment Variables:** All required variables
- **Implementation Status:** Progress tracker for all phases
- **Session History:** What was done in each session
- **Key Decisions:** All architectural decisions with rationale
- **Known Issues & Risks:** Technical and operational risks
- **Questions & Open Items:** Outstanding questions
- **Code Style & Standards:** Guidelines for development
- **Performance Targets:** Response times, resource usage, reliability
- **Future Enhancements:** Out of scope features
- **Quick Reference:** File structure, commands, endpoints
- **Notes for Next Session:** Specific instructions for continuation

### How to Update the Memory Bank

#### After Completing Work
1. **Add a new session entry** at the top of "Session History"
2. **Update the "Implementation Status" section** with completed tasks
3. **Add any new decisions** to "Key Decisions & Rationale"
4. **Document any issues** in "Known Issues & Risks"
5. **Update "Notes for Next Session"** with specific next steps
6. **Update the "Last Updated" date** at the top

#### Session Entry Format
```markdown
### Session N: YYYY-MM-DD
**Mode:** [Architect/Code/Debug/etc.]
**Activities:**
- [List what was done]
- [Be specific about files created/modified]
- [Note any problems encountered]

**Decisions Made:**
- [List any new decisions]
- [Include rationale]

**Issues Encountered:**
- [List any problems]
- [Include solutions]

**Next Steps:**
- [What should be done next]
- [Be specific and actionable]

**Files Modified:**
- [List all files changed]
- [Brief description of changes]
```

#### Updating Implementation Status
- Change `[ ]` to `[x]` for completed tasks
- Change `[x]` to `[-]` for in-progress tasks
- Add new tasks if discovered during implementation
- Remove tasks if no longer needed

---

## Important Architectural Decisions

### Hybrid Deployment
- **Why:** Vercel provides CDN performance, Railway provides always-on backend
- **Frontend (Vercel):** Static HTML + JavaScript, API proxy routes
- **Backend (Railway):** FastAPI, SQLite, APScheduler
- **Communication:** CORS configured, API proxy on Vercel

### Database: SQLite
- **Why:** Free tier compatible, sufficient for single-user, Railway volume mounts
- **Deduplication:** Uses Plaid's `plaid_id` as unique identifier
- **Amount Convention:** Positive = expense, negative = income

### Categorization: Claude API
- **Why:** High accuracy, batch processing, caching minimizes costs
- **Privacy:** Only merchant names sent, never amounts or account data
- **Caching:** Merchant categories cached to minimize API calls

### Alert Threshold: 80%
- **Monthly budget alert:** At $960 (80% of $1,200)
- **Weekly takeout alert:** At $64 (80% of $80)
- **Large transaction alert:** > $100 in Shopping or Takeout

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
BACKEND_URL               # Railway backend URL (for Vercel)
```

### Security Rules
- **NEVER** commit `.env` to version control
- **NEVER** store `PLAID_ACCESS_TOKEN` in database or code
- **ALWAYS** use environment variables for sensitive data
- **ALWAYS** rotate API keys regularly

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

### Frontend Design
- Static HTML with vanilla JavaScript
- Responsive design for mobile/desktop
- API calls to Railway backend
- Loading states and error handling
- Real-time updates (polling or WebSocket)

---

## Testing Requirements

### Unit Tests
- Database models and utilities
- Plaid client functions
- Categorization logic
- Alert conditions
- Dashboard calculations

### Integration Tests
- Full sync pipeline
- Webhook handling
- Alert triggering
- Email sending
- Dashboard data flow

### End-to-End Tests
- User authentication flow
- Transaction sync to dashboard
- Alert firing and delivery
- Weekly digest generation
- Error recovery scenarios

### Performance Testing
- Large dataset handling (1000+ transactions)
- Concurrent sync operations
- Dashboard load times
- API response times
- Memory usage monitoring

---

## Deployment Instructions

### Railway (Backend)
1. Create Railway account and project
2. Connect GitHub repository (backend folder)
3. Configure build settings (Python)
4. Set up volume mount for `data/` directory
5. Add environment variables
6. Deploy

### Vercel (Frontend)
1. Create Vercel account and project
2. Connect GitHub repository (frontend folder)
3. Configure build settings (static site)
4. Set up environment variables (`BACKEND_URL`)
5. Deploy

### Cross-Origin Configuration
- Configure CORS on Railway backend to allow Vercel domain
- Test API calls from Vercel to Railway
- Verify webhook proxy from Vercel to Railway

---

## Common Tasks & Commands

### Backend Development
```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload

# Initialize database
python -m app.db init

# Run tests
pytest

# Sync transactions (manual)
curl http://localhost:8000/sync
```

### Frontend Development
```bash
# Install dependencies
cd frontend
npm install

# Run development server
npm run dev

# Build for production
npm run build
```

---

## Troubleshooting

### Common Issues

#### CORS Errors
- **Problem:** Frontend can't access backend API
- **Solution:** Check CORS configuration in `backend/app/main.py`
- **Verify:** `BACKEND_URL` is correct in Vercel environment variables

#### Database Persistence Issues
- **Problem:** Database resets on deployment
- **Solution:** Verify Railway volume mount is configured
- **Check:** `railway.toml` has correct volume mount path

#### Webhook Not Receiving
- **Problem:** Plaid webhooks not triggering sync
- **Solution:** Check webhook proxy on Vercel
- **Verify:** Webhook URL is correct in Plaid dashboard

#### Categorization Failures
- **Problem:** Claude API calls failing
- **Solution:** Check API key and rate limits
- **Verify:** Merchant cache is working correctly

#### Email Not Sending
- **Problem:** Alerts or digests not delivered
- **Solution:** Check Resend API key and email configuration
- **Verify:** `ALERT_EMAIL` is correct

---

## When to Update the Implementation Plan

Update [`implementation-plan.md`](implementation-plan.md) when:
1. Adding new phases or tasks
2. Changing the critical path
3. Modifying the technology stack
4. Adjusting deployment strategy
5. Adding new requirements
6. Removing obsolete tasks

---

## When to Update the Memory Bank

Update [`memory-bank.md`](memory-bank.md) when:
1. **ALWAYS** after completing work (add session entry)
2. Making new architectural decisions
3. Encountering and solving problems
4. Changing the implementation approach
5. Adding new environment variables
6. Discovering new requirements
7. Completing tasks in the implementation plan

---

## Checklist Before Starting Work

- [ ] Read [`implementation-plan.md`](implementation-plan.md)
- [ ] Read [`memory-bank.md`](memory-bank.md)
- [ ] Check current implementation status
- [ ] Review session history for context
- [ ] Check "Notes for Next Session" for specific instructions
- [ ] Identify which phase/tasks to work on
- [ ] Understand the architecture and data flow
- [ ] Know the code style and standards
- [ ] Be aware of known issues and risks

---

## Checklist After Completing Work

- [ ] Add new session entry to memory bank
- [ ] Update implementation status (mark tasks complete)
- [ ] Document any new decisions made
- [ ] Note any issues encountered and solutions
- [ ] Update "Notes for Next Session"
- [ ] Update "Last Updated" date
- [ ] Verify all changes are documented
- [ ] Ensure memory bank is accurate and complete

---

## Important Reminders

1. **Context First:** Always read the plan and memory bank before starting
2. **Update After Every Session:** Never skip updating the memory bank
3. **Be Specific:** Document exactly what was done, not just "worked on X"
4. **Track Decisions:** Every decision should be documented with rationale
5. **Maintain Continuity:** The memory bank is the single source of truth
6. **Ask Questions:** If something is unclear, check the memory bank or ask the user
7. **Follow Standards:** Adhere to the code style and standards defined
8. **Test Thoroughly:** Don't skip testing, even for small changes
9. **Document Changes:** Update relevant documentation as you work
10. **Stay on Track:** Follow the implementation plan unless user requests otherwise

---

## Quick Reference

### Key Files to Read
- [`implementation-plan.md`](implementation-plan.md) - Complete roadmap
- [`memory-bank.md`](memory-bank.md) - Context and progress
- [`ai-context-rules.md`](ai-context-rules.md) - This file

### Key Files to Edit
- Backend code: `backend/app/*.py`
- Frontend code: `frontend/public/*.html`, `frontend/scripts/*.js`, `frontend/styles/*.css`
- Configuration: `backend/railway.toml`, `frontend/vercel.json`
- Context: `memory-bank.md` (update after every session)

### Key Endpoints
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

**End of AI Context Rules**

Remember: The memory bank is your single source of truth. Read it first, update it last. This ensures continuity across all AI sessions and maintains accurate project context.
