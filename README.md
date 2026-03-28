# BOA-Tracker

A spending accountability tool to stay under $1,200/month with real-time tracking, categorization, and alerts.

## Architecture

- **Frontend:** Static HTML + JavaScript (Vercel)
- **Backend:** FastAPI (Python) (Railway)
- **Database:** SQLite (Railway volume mount)
- **Transaction Source:** Plaid API (BofA OAuth)
- **AI Categorization:** Claude API (Anthropic)
- **Email:** Resend API

## Features

- Real-time transaction sync from Bank of America via Plaid
- AI-powered merchant categorization
- 4-panel dashboard with insights
- Real-time budget alerts (80% threshold)
- Weekly digest emails (Sunday 9am)
- Subscription detection and tracking

## Project Structure

```
boa-tracker/
├── backend/          # Railway deployment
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
├── frontend/         # Vercel deployment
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
├── plans/           # Documentation
│   ├── implementation-plan.md  # Comprehensive 10-phase plan
│   ├── memory-bank.md         # Context and progress tracker
│   ├── ai-context-rules.md    # AI assistant guidelines
│   └── phase-0-setup-guide.md # Setup instructions
└── README.md        # This file
```

## Setup

### Prerequisites

1. Create accounts for:
   - Plaid (https://plaid.com/)
   - Anthropic (https://console.anthropic.com/)
   - Resend (https://resend.com/)
   - Railway (https://railway.app/)
   - Vercel (https://vercel.com/)

2. Install tools:
   - Anaconda or Miniconda (for Python environment)
   - Python 3.9+
   - Node.js 16+
   - Git

### Backend Setup

```bash
# Create conda environment
conda create -n boa-tracker python=3.11

# Activate environment
conda activate boa-tracker

# Install dependencies
cd backend
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Create .env file
cp .env.example .env
# Edit .env with your API keys
```

### Frontend Setup

```bash
# Install dependencies
cd frontend
npm install

# Create .env file
cp .env.example .env
# Edit .env with your backend URL
```

## Development

### Backend Development

```bash
# Activate conda environment
conda activate boa-tracker

# Run development server
cd backend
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
# Run development server
cd frontend
npm run dev

# Build for production
npm run build
```

## Documentation

- [Implementation Plan](plans/implementation-plan.md) - Complete 10-phase roadmap
- [Memory Bank](plans/memory-bank.md) - Context and progress tracker
- [AI Context Rules](plans/ai-context-rules.md) - Guidelines for AI assistants
- [Phase 0 Setup Guide](plans/phase-0-setup-guide.md) - Detailed setup instructions

## Environment Variables

See [backend/.env.example](backend/.env.example) for all required environment variables.

**Important:** Never commit `.env` files to version control. Always use environment variables for sensitive data.

## Deployment

### Railway (Backend)
1. Connect GitHub repository to Railway
2. Configure build settings (Python)
3. Set up volume mount for `data/` directory
4. Add environment variables
5. Deploy

### Vercel (Frontend)
1. Connect GitHub repository to Vercel
2. Configure build settings (static site)
3. Set up environment variables (`BACKEND_URL`)
4. Deploy

## License

MIT
