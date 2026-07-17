# Sprint 3 — AI Story Engine, Companions & Gamification

Builds on Sprint 1 (SaaS foundation) and Sprint 2 (AI homework engine), both
complete. Nothing in Sprint 1/2 was rewritten — Sprint 3 only adds new
models, services, routers, and frontend pages, and reuses the existing
`AIProvider` abstraction, OCR pipeline, and `homework_service`.

Goal: a piece of homework is never shown to the child as homework. It is
analyzed (Sprint 2), turned into practice questions (Sprint 2, reused as-is),
then wrapped in a narrative adventure (Sprint 3) narrated by the child's
chosen AI companion, with XP/coins/streaks/badges on top.

## Companion flow

```mermaid
sequenceDiagram
    participant P as Parent (frontend)
    participant API as /api/v1/companions
    participant DB as child_companions

    P->>API: POST /companions/select {child_id, companion_type}
    API->>DB: upsert ChildCompanion
    DB-->>API: row
    API-->>P: ChildCompanionRead

    Note over API: GET /companions returns the static\nCOMPANION_CATALOG (8 types, no DB read)
    Note over API: GET /companions/current returns the\nchild's row, 404 if none picked yet
```

Companion metadata (name, avatar, personality, greeting, learning style,
encouragement style) is a static catalog in `companion_service.py`
(`COMPANION_CATALOG`) — only the child's *choice* is persisted
(`child_companions.companion_type` + optional `nickname`).

## Story Engine flow

```mermaid
sequenceDiagram
    participant P as Parent (frontend)
    participant Story as StoryAgent
    participant HW as homework_service (Sprint 2, reused)
    participant Comp as companion_service
    participant PM as PromptManager
    participant AI as AIProvider
    participant DB as stories / missions

    P->>Story: POST /story/generate {homework_id}
    Story->>HW: get_owned_homework() [reused]
    alt no practice questions yet
        Story->>HW: generate_practice() [reused, same as Sprint 2]
        HW->>AI: analyze/generate via existing prompts.py
    end
    Story->>Comp: get_or_default_companion() + get_character_memory()
    Comp-->>Story: companion meta + favorite/weak subject (from LearningProgress)
    Story->>PM: build_story_prompt(companion, memory, world, questions)
    PM-->>Story: (system_prompt, user_prompt)
    Story->>AI: generate_story(system_prompt, user_prompt)
    AI-->>Story: title, narrative, companion_intro, missions[]
    Story->>DB: insert Story + one Mission per practice question
    Story-->>P: StoryRead (with missions)
```

Key rule enforced in the prompt (`prompt_manager.py`): the AI **never**
restates the academic question or an answer — it only supplies narrative
flavor text. The actual question text and hints come straight from the
existing `PracticeQuestion` row via `mission.practice_question_id`.

Subject → world mapping (`story_agent.SUBJECT_WORLD_MAP`): math → Treasure
Hunt, science → Space Mission, english → Magic Forest, history → Time Travel,
geography → World Explorer, coding → Robot Factory, anything else → Mystery
Quest (fallback, not a silent failure).

## Mission Engine flow

```mermaid
sequenceDiagram
    participant Child as Child (frontend)
    participant MA as MissionAgent
    participant Game as gamification_service
    participant DB as mission_progress

    Child->>MA: POST /missions/start {mission_id, child_id}
    MA->>DB: create MissionProgress(status=active) [idempotent]
    MA-->>Child: MissionProgressRead

    Child->>MA: POST /missions/complete {mission_progress_id, answer_text}
    MA->>DB: status=completed, answer_text, completed_at
    MA->>Game: grant_xp() + grant_coins() + record_daily_activity()
    Game->>Game: check_and_grant_achievements()
    MA-->>Child: xp_earned, coins_earned, new_achievements[], next_mission_id
```

Mission completion is self-reported (same trust model as Sprint 2's
`PracticeAttempt` — no AI answer-grading was added, to stay in scope).

## Gamification flow

```mermaid
flowchart LR
    A[Mission completed] --> B[grant_xp: total_xp += mission.xp_reward\nlevel = 1 + total_xp // 100]
    A --> C[grant_coins: coins += mission.coin_reward]
    A --> D[record_daily_activity: streak +1 if yesterday,\nreset to 1 if gap, no-op if today]
    B & C & D --> E[check_and_grant_achievements\nagainst seeded Badge catalog]
    E --> F[(Reward rows: xp / coins / badge,\nfor a future 'reward chest' UI)]
```

`GET /gamification/profile` and `GET /achievements` read this state back for
the parent dashboard's XP bar, coin count, level, streak, and badge grid.

## Character memory

`companion_service.get_character_memory()` builds the AI's context window
entirely from **existing** data rather than a new "memory" table:

| Memory item | Source |
|---|---|
| Child name | `children.name` (Sprint 1) |
| Selected companion | `child_companions` (Sprint 3) |
| Favorite / weak subject | `learning_progress` mastery scores (Sprint 2, reused) |
| Current level / world | `gamification_profiles` (Sprint 3) |
| Current streak | `daily_streaks` (Sprint 3) |

## Frontend

- `pages/dashboard/CompanionSelect.tsx` — 8-card picker, shown right after
  creating a child (`ChildForm` now navigates here instead of `/dashboard`).
- `pages/story/StoryView.tsx` — narrative + companion intro + `MissionCard`
  list, reached from `HomeworkDetail`'s new "🚀 Turn into an adventure" button.
- `components/gamification/{XPBar,CompanionCard,MissionCard,AchievementBadge}.tsx`
  — Framer Motion for the XP bar fill and mission-complete reveal.
- `pages/dashboard/Achievements.tsx` — badge grid + adventure history, linked
  from each child card on `DashboardHome`, which also gained a compact
  level/XP/coins/streak summary per child.

## Future sprint dependencies (Sprint 4 — not built here)

Voice conversation, speech-to-text/text-to-speech, realtime AI, avatar
animation, emotion detection, teacher dashboard, and school dashboard all
build on top of the companion/story/mission data model established here
(e.g. TTS would read `story.narrative` / `mission.mission_text` aloud;
avatar animation would key off `companion_type`) but none of that is
implemented in Sprint 3.
