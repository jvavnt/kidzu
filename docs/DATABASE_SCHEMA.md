# Database Schema

PostgreSQL, managed via SQLAlchemy models (`lookbackend/app/models/`) and Alembic
migrations (`lookbackend/alembic/versions/`).

## Entity relationship diagram

```mermaid
erDiagram
    ROLES ||--o{ PARENTS : "has"
    ROLES ||--o{ ROLE_PERMISSIONS : "grants"
    PERMISSIONS ||--o{ ROLE_PERMISSIONS : "granted via"
    PARENTS ||--o{ CHILDREN : "owns"
    PARENTS ||--o{ SUBSCRIPTIONS : "has"
    PARENTS ||--o{ REFRESH_TOKENS : "issues"
    PARENTS ||--o{ EMAIL_VERIFICATION_TOKENS : "issues"
    PARENTS ||--o{ PASSWORD_RESET_TOKENS : "issues"

    ROLES {
        int id PK
        string name UK
        string description
    }
    PERMISSIONS {
        int id PK
        string name UK
        string description
    }
    ROLE_PERMISSIONS {
        int role_id FK
        int permission_id FK
    }
    PARENTS {
        uuid id PK
        string email UK
        string hashed_password
        string full_name
        bool is_active
        bool is_verified
        int role_id FK
        datetime created_at
        datetime updated_at
    }
    CHILDREN {
        uuid id PK
        uuid parent_id FK
        string name
        date date_of_birth
        string avatar_url
        datetime created_at
        datetime updated_at
    }
    SUBSCRIPTIONS {
        uuid id PK
        uuid parent_id FK
        string plan
        string status
        string lemonsqueezy_subscription_id UK
        string lemonsqueezy_customer_id
        datetime current_period_end
        datetime created_at
        datetime updated_at
    }
    REFRESH_TOKENS {
        uuid id PK
        uuid parent_id FK
        string token_hash UK
        datetime expires_at
        bool revoked
        datetime created_at
    }
    EMAIL_VERIFICATION_TOKENS {
        uuid id PK
        uuid parent_id FK
        string token_hash UK
        datetime expires_at
        datetime used_at
        datetime created_at
    }
    PASSWORD_RESET_TOKENS {
        uuid id PK
        uuid parent_id FK
        string token_hash UK
        datetime expires_at
        datetime used_at
        datetime created_at
    }
```

## Notes

- **`roles` / `permissions` / `role_permissions`** implement a lightweight RBAC.
  Sprint 1 seeds two roles (`parent`, `admin`) via `scripts/seed_roles.py`; the
  permission layer exists so new roles/permissions can be added later without a
  schema change.
- **`parents.hashed_password`** is a bcrypt hash (see `app/core/security.py`) —
  raw passwords are never stored or logged.
- **`refresh_tokens` / `email_verification_tokens` / `password_reset_tokens`**
  store only a SHA-256 hash of the token that was actually emailed/cookied; a
  database leak alone can't be used to impersonate a session or reset a
  password. Refresh tokens rotate on every use (old row marked `revoked`, new
  row issued).
- **`subscriptions.status`** is a Postgres enum
  (`free/trialing/active/past_due/cancelled/expired`) kept in sync by the
  LemonSqueezy webhook handler (`app/api/v1/subscriptions.py`). A parent with
  no subscription row is treated as `free`.
- All primary keys except `roles`/`permissions` (small lookup tables, `int`)
  are `UUID`, generated client-side via `uuid4()`.

## Sprint 3 additions — Story Engine, Companions, Gamification

10 new tables, migration `15ab233fe0a0_sprint3_story_engine_companions_.py`
(down-revision of `07849257b31a`, Sprint 2's homework engine).

```mermaid
erDiagram
    CHILDREN ||--o| CHILD_COMPANIONS : "picks"
    CHILDREN ||--o{ STORIES : "stars in"
    HOMEWORK ||--o{ STORIES : "wrapped by"
    STORIES ||--o{ MISSIONS : "contains"
    PRACTICE_QUESTIONS ||--o| MISSIONS : "wrapped by"
    MISSIONS ||--o{ MISSION_PROGRESS : "attempted via"
    CHILDREN ||--o{ MISSION_PROGRESS : "attempts"
    CHILDREN ||--o{ REWARDS : "earns"
    CHILDREN ||--o{ ACHIEVEMENTS : "unlocks"
    BADGES ||--o{ ACHIEVEMENTS : "defines"
    CHILDREN ||--o{ XP_HISTORY : "logs"
    CHILDREN ||--|| DAILY_STREAKS : "tracked by"
    CHILDREN ||--|| GAMIFICATION_PROFILES : "has"

    CHILD_COMPANIONS {
        uuid id PK
        uuid child_id FK "unique"
        enum companion_type
        string nickname
    }
    STORIES {
        uuid id PK
        uuid homework_id FK
        uuid child_id FK
        enum world
        string title
        text narrative
        text companion_intro
        json raw_ai_response
    }
    MISSIONS {
        uuid id PK
        uuid story_id FK
        uuid practice_question_id FK "nullable"
        int sequence_index
        string title
        text mission_text
        text hint_text
        text mini_challenge
        string reward_text
        int xp_reward
        int coin_reward
    }
    MISSION_PROGRESS {
        uuid id PK
        uuid mission_id FK
        uuid child_id FK
        enum status "locked/active/completed"
        text answer_text
        datetime started_at
        datetime completed_at
    }
    REWARDS {
        uuid id PK
        uuid child_id FK
        uuid mission_progress_id FK "nullable"
        enum reward_type "xp/coins/badge"
        int amount
        string badge_code
        string description
        datetime granted_at
    }
    BADGES {
        uuid id PK
        string code UK
        string name
        text description
        string icon
        string criteria
    }
    ACHIEVEMENTS {
        uuid id PK
        uuid child_id FK
        uuid badge_id FK
        datetime earned_at
    }
    XP_HISTORY {
        uuid id PK
        uuid child_id FK
        int amount
        string reason
        uuid reference_id "nullable"
    }
    DAILY_STREAKS {
        uuid id PK
        uuid child_id FK "unique"
        int current_streak
        int longest_streak
        date last_activity_date
    }
    GAMIFICATION_PROFILES {
        uuid id PK
        uuid child_id FK "unique"
        int total_xp
        int coins
        int level
        string current_world
    }
```

- **`missions.practice_question_id`** is how a mission stays tied to the real
  academic content — Sprint 3 never regenerates questions, it wraps the
  `practice_questions` rows Sprint 2 already produces.
- **`badges`** is a small seeded catalog (5 rows, inserted by the migration
  itself via `op.bulk_insert`) — `FIRST_MISSION`, `MISSION_MASTER`, `STREAK_3`,
  `STREAK_7`, `STORY_EXPLORER`. Criteria are evaluated in
  `gamification_service.check_and_grant_achievements()`, not stored as code.
- **`gamification_profiles.level`** is derived (`1 + total_xp // 100`) and
  recomputed on every `grant_xp()` call rather than tracked independently.

## Migrations

```bash
cd lookbackend
alembic revision --autogenerate -m "description"   # after changing a model
alembic upgrade head                                # apply
```

The initial migration (`f0ac173a0224_initial_schema.py`) was generated and
applied against a live Postgres instance as part of building this sprint.
