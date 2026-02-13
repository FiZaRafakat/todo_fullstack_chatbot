# Quickstart: Creative AI Workspace UI Revamp

**Feature**: 008-ai-workspace-revamp
**Branch**: `008-ai-workspace-revamp`

## Prerequisites

- Node.js 18+ and npm/pnpm
- Python 3.11+ with pip
- Git

## Setup

### 1. Switch to feature branch

```bash
git checkout 008-ai-workspace-revamp
```

### 2. Backend setup

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate        # Windows
# source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
```

Create `.env` from example:
```bash
cp .env.example .env
# Edit .env with your COHERE_API_KEY, DATABASE_URL, etc.
```

Start backend:
```bash
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend setup

```bash
cd frontend
npm install
```

Install new dependencies for this feature:
```bash
npm install next-themes framer-motion date-fns cmdk
npm install @radix-ui/react-dialog @radix-ui/react-dropdown-menu @radix-ui/react-tabs @radix-ui/react-select @radix-ui/react-tooltip
```

Create `.env.local` from example:
```bash
cp .env.local.example .env.local
# Ensure NEXT_PUBLIC_API_URL=http://localhost:8000
```

Start frontend:
```bash
npm run dev
```

### 4. Verify

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## Key Files for This Feature

| Area | Files |
|------|-------|
| Theme system | `frontend/app/globals.css`, `frontend/app/layout.tsx`, `frontend/tailwind.config.ts` |
| Task model | `backend/app/models/task.py`, `backend/app/schemas/task.py` |
| Task UI | `frontend/components/tasks/*` |
| Chat UI | `frontend/components/chat/*` |
| Auth | `backend/app/api/routes/auth.py`, `frontend/lib/auth.ts` |
| AI agent | `backend/app/agent/tools.py`, `backend/app/mcp/server.py` |

## Development Order

Follow the phases in `plan.md`:
1. Design System Foundation (theme + glassmorphism)
2. Task Model & Backend (new fields + endpoints)
3. Task UI Enhancements (frontend components)
4. Chatbot UI Refinement
5. Authentication Upgrade
6. AI Workspace Features
7. Premium Features (command palette + focus mode)
