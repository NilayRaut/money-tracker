# Phase 0: Project Setup & Infrastructure - Manual Setup Guide

This guide outlines all the manual steps you need to complete before we can start implementing the BOA-Tracker project.

---

## Prerequisites

### Required Accounts
Before starting, you'll need to create accounts for the following services:

1. **Plaid** (for Bank of America transaction sync)
   - Visit: https://plaid.com/
   - Sign up for a developer account
   - Get your `PLAID_CLIENT_ID` and `PLAID_SECRET`

2. **Anthropic** (for Claude AI categorization)
   - Visit: https://console.anthropic.com/
   - Sign up for an account
   - Get your `ANTHROPIC_API_KEY`

3. **Resend** (for email alerts)
   - Visit: https://resend.com/
   - Sign up for an account
   - Get your `RESEND_API_KEY`
   - Verify your sender email domain

4. **Railway** (for backend deployment)
   - Visit: https://railway.app/
   - Sign up for an account
   - Connect your GitHub account

5. **Vercel** (for frontend deployment)
   - Visit: https://vercel.com/
   - Sign up for an account
   - Connect your GitHub account

### Required Tools
Ensure you have these installed on your local machine:
- Anaconda or Miniconda (for Python environment management)
- Python 3.9 or higher
- conda (package manager)
- Node.js 16 or higher (for frontend)
- npm (Node package manager)
- Git

---

## Step 1: Create Project Structure

### Create the main project directory
```bash
mkdir boa-tracker
cd boa-tracker
```

### Create directory structure
```bash
# Backend directory (Railway)
mkdir -p backend/app
mkdir -p backend/data
mkdir -p backend/tests
mkdir -p backend/scripts

# Frontend directory (Vercel)
mkdir -p frontend/public
mkdir -p frontend/api
mkdir -p frontend/styles
mkdir -p frontend/scripts

# Plans directory
mkdir -p plans
```

### Verify structure
Your directory structure should look like this:
```
boa-tracker/
├── backend/
│   ├── app/
│   ├── data/
│   ├── tests/
│   └── scripts/
├── frontend/
│   ├── public/
│   ├── api/
│   ├── styles/
│   └── scripts/
└── plans/
```

---

## Step 2: Initialize Git Repository

### Initialize Git
```bash
cd boa-tracker
git init
```

### Create .gitignore file
Create a file named `.gitignore` in the root directory with the following content:

```gitignore
# Environment variables
.env
.env.local
.env.*.local

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST
.venv/
env/
venv/
ENV/
env.bak/
venv.bak/
*.pyc
*.pyo
*.pyd

# Database
backend/data/*.db
backend/data/*.db-journal
backend/data/*.db-shm
backend/data/*.db-wal

# Logs
*.log
logs/
*.log.*

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Node
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
.pnpm-debug.log*

# Vercel
.vercel/

# Railway
.railway/

# Testing
.pytest_cache/
.coverage
htmlcov/
```

### Commit initial structure
```bash
git add .
git commit -m "Initial project structure"
```

---

## Step 3: Set Up Backend (Railway)

### Create virtual environment
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Create requirements.txt
Create `backend/requirements.txt` with the following content:

```txt
# FastAPI and server
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6

# Database
sqlalchemy==2.0.23
aiosqlite==0.19.0

# Plaid
plaid-python==16.4.0

# Claude API
anthropic==0.7.8

# Email
resend==0.8.0

# Scheduler
apscheduler==3.10.4

# Configuration
python-dotenv==1.0.0
pydantic-settings==2.1.0

# Utilities
httpx==0.25.2
pydantic==2.5.2
```

### Create requirements-dev.txt
Create `backend/requirements-dev.txt` with the following content:

```txt
-r requirements.txt

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0

# Code quality
black==23.11.0
ruff==0.1.6
mypy==1.7.1
```

### Install dependencies
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### Create .env.example
Create `backend/.env.example` with the following content:

```env
# Plaid Configuration
PLAID_CLIENT_ID=your_plaid_client_id_here
PLAID_SECRET=your_plaid_secret_here
PLAID_ACCESS_TOKEN=your_plaid_access_token_here
PLAID_ENV=sandbox

# Anthropic API (Claude)
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Resend API (Email)
RESEND_API_KEY=your_resend_api_key_here
RESEND_FROM_EMAIL=your_email@example.com

# Alert Configuration
ALERT_EMAIL=your_email@example.com

# Budget Configuration
MONTHLY_BUDGET=1200
FOOD_WEEKLY_LIMIT=80
WARN_THRESHOLD=0.80

# Application Configuration
APP_NAME=BOA-Tracker
APP_VERSION=0.1.0
DEBUG=true
LOG_LEVEL=INFO

# Database Configuration
DATABASE_URL=sqlite:///./data/tracker.db

# CORS Configuration (Vercel frontend)
FRONTEND_URL=http://localhost:3000
ALLOWED_ORIGINS=http://localhost:3000,https://your-vercel-app.vercel.app
```

### Create railway.toml
Create `backend/railway.toml` with the following content:

```toml
[build]
builder = "NIXPACKS"

[deploy]
startCommand = "uvicorn app.main:app --host 0.0.0.0 --port $PORT"
healthcheckPath = "/health"
healthcheckTimeout = 300
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 10

[[services]]
name = "web"
servicePlan = "free"
```

---

## Step 4: Set Up Frontend (Vercel)

### Create package.json
Create `frontend/package.json` with the following content:

```json
{
  "name": "boa-tracker-frontend",
  "version": "0.1.0",
  "description": "BOA-Tracker Frontend Dashboard",
  "scripts": {
    "dev": "vercel dev",
    "build": "echo 'No build step needed for static HTML'",
    "start": "vercel dev",
    "lint": "echo 'No linting configured'"
  },
  "keywords": [
    "finance",
    "tracker",
    "dashboard"
  ],
  "author": "",
  "license": "MIT"
}
```

### Create vercel.json
Create `frontend/vercel.json` with the following content:

```json
{
  "version": 2,
  "builds": [
    {
      "src": "public/**",
      "use": "@vercel/static"
    },
    {
      "src": "api/**/*.js",
      "use": "@vercel/node"
    }
  ],
  "routes": [
    {
      "src": "/api/(.*)",
      "dest": "/api/$1"
    },
    {
      "src": "/(.*)",
      "dest": "/public/$1"
    }
  ],
  "env": {
    "BACKEND_URL": "@backend-url"
  }
}
```

### Create .env.example
Create `frontend/.env.example` with the following content:

```env
# Backend API URL (Railway)
BACKEND_URL=http://localhost:8000
```

---

## Step 5: Create Placeholder Files

### Backend placeholders
Create these empty files in `backend/app/`:
```bash
touch backend/app/__init__.py
touch backend/app/main.py
touch backend/app/config.py
touch backend/app/db.py
touch backend/app/plaid_client.py
touch backend/app/categorize.py
touch backend/app/alerts.py
touch backend/app/digest.py
touch backend/app/api.py
```

### Frontend placeholders
Create these empty files in `frontend/public/`:
```bash
touch frontend/public/index.html
```

Create these empty files in `frontend/api/`:
```bash
touch frontend/api/sync.js
touch frontend/api/webhook.js
touch frontend/api/transactions.js
touch frontend/api/budget.js
touch frontend/api/takeout.js
touch frontend/api/subscriptions.js
touch frontend/api/week-over-week.js
```

Create these empty files in `frontend/styles/`:
```bash
touch frontend/styles/dashboard.css
```

Create these empty files in `frontend/scripts/`:
```bash
touch frontend/scripts/dashboard.js
```

---

## Step 6: Create README

Create `README.md` in the root directory with the following content:

```markdown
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
├── frontend/         # Vercel deployment
└── plans/           # Documentation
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
   - Python 3.9+
   - Node.js 16+
   - Git

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
```

### Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
# Edit .env with your backend URL
```

## Documentation

- [Implementation Plan](plans/implementation-plan.md)
- [Memory Bank](plans/memory-bank.md)
- [AI Context Rules](plans/ai-context-rules.md)
- [Phase 0 Setup Guide](plans/phase-0-setup-guide.md)

## License

MIT
```

---

## Step 7: Copy Planning Documents

Copy the planning documents to the plans directory:

```bash
# If the planning documents are in the current directory
cp implementation-plan.md plans/
cp memory-bank.md plans/
cp ai-context-rules.md plans/
cp phase-0-setup-guide.md plans/
```

---

## Step 8: Verify Setup

### Check backend setup
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python --version  # Should show Python 3.9+
pip list  # Should show installed packages
```

### Check frontend setup
```bash
cd frontend
npm --version  # Should show npm version
ls node_modules  # Should exist (after npm install)
```

### Check project structure
```bash
cd ..
tree -L 2  # Or use 'ls -R' on systems without tree
```

---

## Step 9: Commit Initial Setup

```bash
cd boa-tracker
git add .
git commit -m "Complete Phase 0: Project setup and infrastructure"
```

---

## What's Next?

After completing these manual steps, you're ready to begin Phase 1: Database Layer. The AI assistant will help you:

1. Create SQLAlchemy models for transactions, merchants, and budgets
2. Implement database initialization
3. Add database utilities and helper functions
4. Write unit tests for the database layer

---

## Troubleshooting

### Python virtual environment issues
```bash
# If venv creation fails, try:
python3 -m venv venv

# If activation fails, check your shell:
# For bash/zsh: source venv/bin/activate
# For fish: source venv/bin/activate.fish
# For Windows cmd: venv\Scripts\activate.bat
# For Windows PowerShell: venv\Scripts\Activate.ps1
```

### npm install issues
```bash
# Clear npm cache if needed:
npm cache clean --force

# Use a different registry if needed:
npm install --registry=https://registry.npmjs.org/
```

### Git issues
```bash
# If .gitignore isn't working:
git rm -r --cached .
git add .
git commit -m "Update .gitignore"
```

---

## Checklist

Use this checklist to verify you've completed all manual steps:

- [ ] Created all required service accounts (Plaid, Anthropic, Resend, Railway, Vercel)
- [ ] Installed required tools (Python, Node.js, Git)
- [ ] Created project directory structure
- [ ] Initialized Git repository
- [ ] Created .gitignore file
- [ ] Set up backend virtual environment
- [ ] Created backend requirements files
- [ ] Installed backend dependencies
- [ ] Created backend .env.example
- [ ] Created railway.toml
- [ ] Created frontend package.json
- [ ] Created frontend vercel.json
- [ ] Created frontend .env.example
- [ ] Created all placeholder files
- [ ] Created README.md
- [ ] Copied planning documents to plans/ directory
- [ ] Verified backend setup
- [ ] Verified frontend setup
- [ ] Committed initial setup to Git

---

**Once you've completed all these steps, let the AI assistant know and we'll begin Phase 1: Database Layer!**
