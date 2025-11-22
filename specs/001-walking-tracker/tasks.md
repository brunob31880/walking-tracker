# Tasks: Walking Tracker Experience

**Input**: Design documents from `/specs/001-walking-tracker/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Priority note**: Two P1 stories (US1, US2) define the MVP and must be executed before any lower-priority work. Tasks below highlight parallel candidates with `[P]` markers to maximize velocity.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish repo structure, toolchains, and automation baselines.

- [x] T001 Create `backend/`, `frontend/`, and `infrastructure/` directories per plan.md, add README stubs describing responsibilities.
- [x] T002 Initialize SvelteKit + TypeScript project with Tailwind CSS, DaisyUI, Chart.js in `frontend/`, including base layout and routing scaffolds.
- [x] T003 Initialize FastAPI app in `backend/app/` with uv/poetry project metadata, `main.py`, and settings module wired to environment variables.
- [x] T004 [P] Configure linting, formatting, and type-check scripts (ESLint, Prettier, svelte-check, Ruff, mypy) plus shared `Makefile` aliases at repo root.
- [x] T005 [P] Bootstrap GitHub Actions pipelines in `infrastructure/github-actions/ci.yml` covering frontend + backend install, lint, and test matrices.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that all stories depend on.

- [x] T006 Document Supabase, Vercel, Railway env variables in `infrastructure/env/.env.example` and wire `frontend/.env.example` + `backend/.env.example` loaders.
- [x] T007 Create initial Alembic migration in `backend/migrations/versions/` for User, HealthProfile, PlanVersion, WalkSession, ReminderNotification, BadgeCatalog/Grant, ExportRequest.
- [ ] T008 Implement SQLAlchemy models + Pydantic schemas for shared entities in `backend/app/models/` and `backend/app/schemas/`.
- [ ] T009 Configure FastAPI application factory, dependency injection (DB session, current user), and router mounts in `backend/app/core/app.py` and `backend/app/api/router.py`.
- [ ] T010 Wire Supabase Auth JWT verification + webhook handler in `backend/app/services/auth.py` and register background worker skeleton under `backend/app/workers/`.

*Checkpoint*: setup + foundational complete ⇒ user stories can start.

---

## Phase 3: User Story 1 – Sécuriser mon compte et mon profil (Priority: P1) 🎯 MVP

**Goal**: Allow a new walker to sign up, complete health profile, and receive a personalized walking plan.

**Independent Test**: From a clean account, complete onboarding and verify `/v1/profiles` + `/v1/plans/current` return populated data and the frontend shows plan details without touching other stories.

### Story Tests (recommended)

- [ ] T011 [P] [US1] Add contract + schema tests for `/v1/profiles` and `/v1/plans/current` in `backend/tests/contract/test_profiles.py`.

### Implementation

- [ ] T012 [P] [US1] Build HealthProfile repository/service in `backend/app/services/profile_service.py` leveraging models + validation.
- [ ] T013 [US1] Implement `/v1/profiles/me` GET/PUT endpoints in `backend/app/api/v1/profiles.py` with authorization + audit logging.
- [ ] T014 [P] [US1] Implement plan generation engine (duration, distance, frequency rules) in `backend/app/services/plan_engine.py` with unit tests.
- [ ] T015 [US1] Expose `/v1/plans/current` and recalculation handler in `backend/app/api/v1/plans.py`, enqueue recalcs to worker queue.
- [ ] T016 [P] [US1] Create onboarding + profile form flows in `frontend/src/routes/(auth)/signup/+page.svelte` and `frontend/src/routes/profile/+page.svelte` with Supabase Auth hooks.
- [ ] T017 [US1] Display generated plan summary card and readiness checklist in `frontend/src/routes/dashboard/+page.svelte` after onboarding, gating downstream features until profile complete.

---

## Phase 4: User Story 2 – Enregistrer une marche quotidienne même hors ligne (Priority: P1)

**Goal**: Enable users to record sessions offline, queue them locally, and sync reliably.

**Independent Test**: In offline mode, capture a walk, stop it, reconnect, and verify the session appears once in history with correct metrics and sync status.

### Story Tests (recommended)

- [ ] T018 [P] [US2] Create contract tests for `/v1/sessions` CRUD + sync fields in `backend/tests/contract/test_sessions.py`.

### Implementation

- [ ] T019 [US2] Implement WalkSession repository + dedup logic in `backend/app/services/session_service.py`.
- [ ] T020 [US2] Add `/v1/sessions` POST/GET/PATCH endpoints in `backend/app/api/v1/sessions.py` with server-side conflict detection.
- [ ] T021 [P] [US2] Implement IndexedDB store + data adapters in `frontend/src/lib/stores/sessionStore.ts` for offline captures.
- [ ] T022 [P] [US2] Build service worker + Background Sync queue in `frontend/src/lib/workers/service-worker.ts` to flush sessions when network returns.
- [ ] T023 [US2] Create session recorder UI (start/pause/resume/finish) in `frontend/src/routes/sessions/+page.svelte` with live metrics + battery-safe GPS usage.
- [ ] T024 [US2] Implement sync status history list with filtering in `frontend/src/routes/sessions/history/+page.svelte`, ensuring no duplicates after replays.

---

## Phase 5: User Story 3 – Visualiser ma progression et mes badges (Priority: P2)

**Goal**: Provide a responsive dashboard with stats, trends, and gamification badges plus export capabilities.

**Independent Test**: With seeded sessions and badges, the dashboard loads under 2 seconds on mobile, shows KPIs, charts, and earned badges; export generates downloadable CSV/PDF.

### Implementation

- [ ] T025 [P] [US3] Build materialized/stat view generators in `backend/app/services/stat_aggregator.py` and schedule refresh jobs in `backend/app/workers/stats_worker.py`.
- [ ] T026 [US3] Implement `/v1/dashboard/stats` endpoint in `backend/app/api/v1/stats.py` using cached aggregates.
- [ ] T027 [US3] Implement badge evaluation job + `/v1/badges` endpoint in `backend/app/api/v1/badges.py`, persisting grants in BadgeGrant table.
- [ ] T028 [P] [US3] Create reusable Chart.js components (line, bar, radial) in `frontend/src/lib/components/charts/` with data adapters.
- [ ] T029 [US3] Build dashboard layout in `frontend/src/routes/dashboard/+page.svelte` integrating charts, adherence cards, badge gallery, and performance budget logging.
- [ ] T030 [US3] Implement export request workflow (CSV/PDF generation + Supabase Storage link) via `/v1/export` endpoint and frontend action in `frontend/src/routes/settings/export/+page.svelte`.

---

## Phase 6: User Story 4 – Recevoir des rappels adaptés à mon plan (Priority: P3)

**Goal**: Deliver configurable reminders across push/email/SMS with snooze/ignore actions syncing to plans.

**Independent Test**: Schedule a plan, receive push + fallback email before the session, snooze it, and verify plan + reminders reschedule accordingly.

### Implementation

- [ ] T031 [P] [US4] Extend migrations/models for ReminderNotification + delivery preferences in `backend/app/models/reminder.py`.
- [ ] T032 [US4] Implement reminder scheduling service + `/v1/reminders` endpoints in `backend/app/api/v1/reminders.py` with snooze/cancel logic.
- [ ] T033 [US4] Deploy Supabase Edge Function / serverless task in `backend/app/workers/notifications.py` (or Supabase) to send email/SMS fallbacks using service role keys.
- [ ] T034 [P] [US4] Create notification preferences + calendar view UI in `frontend/src/routes/reminders/+page.svelte` with DaisyUI modals for snooze/skip.
- [ ] T035 [US4] Wire push subscription + action handlers (start, snooze, ignore) in `frontend/src/lib/workers/service-worker.ts` and ensure analytics logging.

---

## Phase 7: Polish & Cross-Cutting Concerns

- [ ] T036 [P] Update `quickstart.md` and `frontend/README.md` with latest setup, offline testing, and deployment notes.
- [ ] T037 Add end-to-end Playwright scenario covering onboarding → offline session → dashboard validation in `frontend/tests/e2e/offline.spec.ts`.
- [ ] T038 Perform accessibility + performance tuning (Lighthouse, aria labels, reduced-motion) across `frontend/src/routes/` screens.
- [ ] T039 Conduct security & privacy review: rate limiting, data retention, GDPR consent, document findings in `docs/security.md`.

---

## Dependencies & Execution Order

1. **Phase 1 → Phase 2**: Foundational tasks block every user story; both P1 stories wait for DB/auth readiness.
2. **User Story order**: Follow priority — US1 (P1) → US2 (P1) → US3 (P2) → US4 (P3). US1 and US2 can run in parallel *after* Phase 2 if team capacity allows, but delivering US1 first defines the MVP.
3. **Exports & reminders** depend on prior entities/services being available (PlanVersion, Sessions, Badges).
4. **Polish** waits until desired user stories are complete.

## Parallel Execution Opportunities

- Setup tooling (T004, T005) can run alongside project initialization since they touch distinct files.
- During US1, backend plan engine (T014) and frontend onboarding (T016) proceed in parallel after schemas exist.
- US2 offline client tasks (T021, T022) can run parallel to backend sync endpoints (T019, T020).
- US3 chart components (T028) can develop while backend stats endpoints (T025–T027) finalize payloads (mock contracts from `contracts/openapi.yaml`).
- Reminder UI (T034) can iterate independently once APIs (T032) are stubbed.

## Implementation Strategy (Priority-Focused)

1. Complete Phases 1–2 rapidly to unblock MVP work.
2. Deliver **MVP = US1 + US2**: they are both Priority P1. Finish US1 first (accounts + profiles) to unlock plan context, then US2 (offline tracking) for daily value.
3. Iterate on US3 (dashboard, badges, exports) for engagement metrics (P2).
4. Add US4 reminders (P3) to drive adherence once core experience is stable.
5. Use `research.md` assumptions for defaults; revisit if implementation reveals gaps.

## Task Counts & Coverage

- **Total tasks**: 39
- **Per phase**: Setup 5, Foundational 5, US1 7, US2 7, US3 6, US4 5, Polish 4.
- **Parallel tags**: 12 tasks marked `[P]` for concurrent execution.
- **Independent tests**: Each story lists validation criteria; contract tests included for US1 & US2 to protect APIs.
- **MVP scope**: Complete phases 1–2 + US1 + US2. This delivers secure onboarding, personalized plans, and offline session tracking.
