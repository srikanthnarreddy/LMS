# Leads Management System — frontend

React + Tailwind (Vite) app that calls the FastAPI backend in `../backend`.

## Backend first

```bash
cd backend
pip install -r requirements.txt --break-system-packages   # or use a venv
# set DATABASE_URL to your Postgres instance, e.g.:
export DATABASE_URL=postgresql+psycopg2://lms_user:password@localhost:5432/lms_db
uvicorn main:app --reload           # starts on http://localhost:8000
python seed.py                      # creates demo accounts (password: demo1234)
```

## Frontend

```bash
cd frontend
npm install
cp .env.example .env                # adjust VITE_API_BASE_URL if needed
npm run dev                         # starts on http://localhost:5173
```

Log in with one of the seeded accounts: `priya.exec` (Executive), `arjun.cards` /
`leela.loan` (Team Member), or `sameer.mgr` (Manager) — password `demo1234` for all.

- **Executive** → creates and routes new cases ("New case" tab).
- **Team Member** → sees only their team's queue, can reassign or resolve a case.
- **Manager** → approves or sends back cases pending closure.

The login token from `POST /auth/login` is a placeholder string (see `routers/auth.py`)
— swap it for a real signed JWT before deploying this anywhere real.
