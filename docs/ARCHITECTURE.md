# Architecture — Sprint 1

Two independent apps, no shared code: a FastAPI backend and a Vite/React SPA,
talking over a versioned REST API. No AI features live here yet — this sprint
is the SaaS foundation only (auth, database, parent dashboard, child CRUD,
admin skeleton, landing/pricing, subscription scaffolding).

## Backend — `lookbackend/`

```
app/
  main.py              FastAPI app: CORS, logging, router mount, /health
  core/
    config.py          pydantic-settings Settings, loaded from .env
    security.py         bcrypt hashing, JWT access tokens, opaque token hashing
    redis.py             Redis client (async)
    rate_limit.py        Redis INCR+EXPIRE fixed-window limiter
  db/
    base.py               SQLAlchemy declarative Base (nothing else — see below)
    session.py            engine, SessionLocal, get_db dependency
  models/                 One file per table; app/models/__init__.py imports
                           them all in dependency order for anywhere that
                           needs the full mapper registry (Alembic, scripts)
  schemas/                 Pydantic request/response models, one file per domain
  api/
    deps.py                 get_current_parent, require_role() dependencies
    v1/
      auth.py                register/login/refresh/logout/forgot/reset/verify
      parents.py               GET/PATCH /parents/me
      children.py               full CRUD, scoped to the authenticated parent
      subscriptions.py           me / checkout / LemonSqueezy webhook
      admin.py                    role-gated parent list/detail/suspend/stats
      router.py                   aggregates the above under /api/v1
  services/
    email.py                     send_email() — logs to console in dev
    lemonsqueezy.py                checkout URL builder + webhook HMAC verify
scripts/
  seed_roles.py                    seeds roles/permissions + a bootstrap admin
alembic/                           migrations (env.py imports app.models)
```

**Why `app/db/base.py` only defines `Base`, nothing else:** early in this
build, `base.py` also imported every model (so Alembic could see them via
`Base.metadata`). That created a circular import — any code that imported a
model directly (e.g. `app.models.parent`) before `app.db.base` had run would
trigger `base.py`, which would try to import that same model module while it
was still mid-initialization. The fix: `base.py` stays a pure `Base`
definition; `app/models/__init__.py` is the one place that imports every
model (in dependency order), and Alembic's `env.py` does `import app.models`
before reading `Base.metadata`.

**Auth:** JWT access tokens (15 min, HS256) are returned in the response body
and held in memory on the frontend. Refresh tokens are opaque random strings,
stored server-side only as a SHA-256 hash, and shipped as an httpOnly
`SameSite=Lax` cookie scoped to `/api/v1/auth`. Every refresh rotates the
token (old row revoked, new row + cookie issued). Login/forgot-password/
resend-verification are rate-limited per-key via Redis.

**LemonSqueezy:** `services/lemonsqueezy.py` builds hosted checkout URLs and
verifies webhook HMAC signatures. With no API key configured, checkout
returns a 503 with a clear message instead of crashing — the whole
integration is scaffolding until real store credentials exist.

## Frontend — `lookfrontend/`

Existing Vite + React 19 + TypeScript app, extended in place (kept, not
replaced with Next.js, per an explicit product decision this sprint).

```
src/
  main.tsx                BrowserRouter + QueryClientProvider + AuthProvider
  App.tsx                  route table (public / ProtectedRoute / AdminRoute)
  lib/
    apiClient.ts            axios instance; request interceptor attaches the
                             in-memory access token; response interceptor
                             retries once through /auth/refresh on a 401
    auth/AuthContext.tsx      owns the access token + parent profile; runs one
                                silent-refresh attempt on mount (see gotcha below)
  hooks/                     TanStack Query wrappers: useChildren, useSubscription,
                              useAdminParents, useAdminStats, ...
  pages/                     Landing, Pricing, auth/*, dashboard/*, admin/*
  components/
    layout/                  Navbar, Footer, ProtectedRoute, AdminRoute
    ui/                      Button, Input, Card
  types/api.ts               TS types mirroring the backend Pydantic schemas
```

**Gotcha worth knowing if you touch `AuthContext.tsx`:** the mount-time
silent-refresh effect intentionally has no "cancelled on unmount" guard.
`AuthProvider` sits at the app root and never really unmounts in production —
but React 18 StrictMode's dev-only simulated mount→unmount→remount would set
a naive `cancelled` flag before the (one and only) in-flight request
resolved, silently discarding a successful refresh. A `hasAttemptedRefresh`
ref prevents StrictMode from firing a second, competing `/auth/refresh` call
(refresh tokens rotate on use, so two concurrent calls means the second one
invalidates what the first just issued); a second ref (`authEstablishedRef`)
stops that same stale attempt from overwriting a session an explicit
login/register already established in the meantime.

## Sprint 3 additions — Story Engine, Companions, Gamification

Extends the Sprint 2 homework engine; nothing existing was rewritten. New
backend modules:

```
models/companion.py       ChildCompanion, CompanionType enum
models/story.py            Story, Mission, MissionProgress, StoryWorld, MissionStatus
models/gamification.py     Reward, Badge, Achievement, XPHistory, DailyStreak,
                            GamificationProfile
services/companion_service.py   static COMPANION_CATALOG + selection + character memory
                                 (reuses Sprint 2's LearningProgress for favorite/weak subject)
services/story_agent.py          StoryAgent — reuses homework_service.generate_practice()
                                  for the academic content, then calls AIProvider.generate_story()
                                  to wrap it in narrative; never invents questions itself
services/mission_agent.py        mission start/complete lifecycle + reward granting
services/gamification_service.py XP/coins/level/streak/achievement bookkeeping
services/ai/prompt_manager.py    PromptManager.build_story_prompt() — the only place
                                  Sprint 3 prompt strings are built
api/v1/companions.py, story.py, missions.py, gamification.py
```

`AIProvider` (Sprint 2's `services/ai/base.py`) gained one abstract method,
`generate_story()`, implemented by all three existing providers (Gemini/OpenAI/
Ollama) by reusing their existing `_generate`/`_chat` JSON-completion helpers —
no new provider classes. Agents never call providers directly, only through
`AIProvider`.

See [SPRINT3.md](SPRINT3.md) for the full flow diagrams.

## Cross-cutting

- **Docker Compose** (`docker-compose.yml`, repo root): `db` (Postgres 16,
  host port **5433** — 5432 is intentionally avoided since a native Postgres
  install may already be bound to it), `redis` (Redis 7), `backend` (built
  from `lookbackend/Dockerfile`, runs `alembic upgrade head` then `uvicorn`
  via `docker-entrypoint.sh`). The frontend runs locally via `npm run dev`,
  not in Compose — Vite's dev server/HMR doesn't need containerizing.
- **API docs:** FastAPI serves them automatically at `/docs` (Swagger) and
  `/redoc` — no separate doc generation step.
