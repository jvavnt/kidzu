# Kidzu AI

An AI-powered learning platform for kids. **Sprint 1** built the SaaS
foundation (auth, database, parent dashboard, child CRUD, admin skeleton,
subscription scaffolding). **Sprint 2** added the AI homework engine (OCR,
subject/topic analysis, practice question generation, learning reports).
**Sprint 3** turns homework into an interactive adventure: each child picks
an AI companion, homework becomes a story with missions, and XP/coins/levels/
streaks/badges track progress — see [docs/SPRINT3.md](docs/SPRINT3.md).

- `lookbackend/` — FastAPI + PostgreSQL + SQLAlchemy + Alembic + Redis + JWT
- `lookfrontend/` — React 19 + Vite + TypeScript + TailwindCSS + React Router
  + TanStack Query + Framer Motion
- `docs/` — [architecture](docs/ARCHITECTURE.md),
  [database schema](docs/DATABASE_SCHEMA.md), and
  [Sprint 3: Story Engine, Companions & Gamification](docs/SPRINT3.md)

## Quick start

```bash
# 1. Backend env
cp lookbackend/.env.example lookbackend/.env

# 2. Postgres + Redis + API (Docker)
docker compose up -d db redis
docker compose up -d --build backend

# 3. Seed roles + a bootstrap admin (admin@kidzu.ai / ChangeMe123!)
docker compose exec backend python -m scripts.seed_roles

# 4. Frontend
cd lookfrontend
cp .env.example .env
npm install
npm run dev
```

- API: http://localhost:8000 (docs at `/docs`, `/redoc`)
- Frontend: http://localhost:5173
- Postgres is exposed on host port **5433** (not 5432 — see
  [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for why)

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and
[docs/DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md) for how it's put together.
