# amaply application skeleton

[Português](README.pt.md)

Skeleton of the amaply platform for Sprint 1, built by Joana Rocha (Enabler story) so that Bendik Halstensen and Rodrigo Monteiro can develop their stories in parallel. It contains working sign-in with roles, an animated interface, English/Portuguese translation and one empty module per user story.

## Stack and justification

| Layer | Choice | Why |
|---|---|---|
| API | Python 3.11 + FastAPI | Python was decided in the planning meeting of 3 December 2026. FastAPI was chosen afterwards (proposal, to be confirmed by the team) because it generates the OpenAPI/Swagger documentation that the meeting also decided, at `/docs`, with no extra work. |
| Database | MongoDB 7 (Docker) | Decided in the meeting. Local instance through `docker-compose.yml`. |
| Frontend | React 18 + TypeScript + Vite | React decided in the meeting. Vite gives a fast dev server and proxies `/api` to the backend. |
| Interface | framer-motion, plain CSS variables, Inter font | Animations and the Apple-like style requested by Joana; no UI framework, so the whole look lives in `frontend/src/styles.css`. |
| Translation | i18next | English is the reference language, Portuguese is the translation (meeting decision). Texts are in `frontend/src/i18n/en.json` and `pt.json`. |
| Authentication | JWT (PyJWT) + bcrypt | Role-based access (NFR-S-04) and hashed passwords (NFR-S-03). |
| Notifications | In-app, stored in MongoDB, polled every 15 s | Decided for the demo. Backend helper: `services/notifications.py` (`notify(...)`). |

## Run it

Prerequisites: Python 3.11+, Node 18+, Docker.

```
cd app
docker compose up -d                       # MongoDB

cd backend
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt     # Windows (use .venv/bin/pip on macOS/Linux)
.venv\Scripts\python -m amaply_api.seed           # demo users
.venv\Scripts\python -m uvicorn amaply_api.main:app --reload --port 8000

cd ../frontend                             # in another terminal
npm install
npm run dev                                # http://localhost:5173
```

API documentation (Swagger): http://localhost:8000/docs. Backend tests: `.venv\Scripts\python -m pytest` in `backend`.

Demo users (development only, password `amaply123`): `coordinator@example.com` (AMAP manager and co-producer of AMAP Porto), `producer@example.com` (producer in AMAP Porto, co-producer in AMAP Braga), `coproducer@example.com` (co-producer of AMAP Porto). The first two show that one account can hold several roles (SRS FR-02) and belong to several AMAPs (SRS FR-03). Remove the demo block in `frontend/src/pages/Login.tsx` and change `JWT_SECRET` before any real deployment.

## Shared database (MongoDB Atlas, free tier)

To let the three members work on the same data, use one MongoDB Atlas cluster (free M0 plan) instead of the local Docker instance. The application does not change: only `MONGO_URL` does.

Set-up, done once by one member (Joana):

1. Create a free account at mongodb.com/atlas and a free cluster (M0), preferably in a European region.
2. Database Access: create one database user (username and strong password) for the team.
3. Network Access: allow access from anywhere (`0.0.0.0/0`). This is needed because the members connect from different networks; it is acceptable only for a course project with demo data and a strong password.
4. Connect, Drivers: copy the connection string (`mongodb+srv://...`).
5. Share the string with the other two members privately (not in the repository, chat history of the course or the report).
6. Each member copies `backend/.env.example` to `backend/.env` and sets `MONGO_URL` to that string. `.env` is git-ignored.
7. One member runs `python -m amaply_api.seed` once; the seed is idempotent, so running it again is harmless.

Rules for a shared database: everyone sees everyone's data, so agree on collection names per story before creating them (suggested: one collection per module, named like the module, for example `products`, `periods`, `offers`); do not drop collections; use a different `DB_NAME` (for example `amaply_joana`) for experiments that could damage shared data. The free tier has 512 MB, enough for the demo.

## How each member adds a story

1. Own files only, to avoid merge conflicts: backend `backend/amaply_api/routers/<module>.py`, frontend a new page in `frontend/src/pages/`, plus the texts of the module in `en.json` and `pt.json`.
2. Backend: replace the stub endpoint. Always filter by `user.amap_id` (multi-AMAP) and declare the allowed roles with `require_roles(...)`. `user.amap_id` and `user.role` are the AMAP and role the user is acting in now (see below).

### Accounts, AMAPs and roles

Source: SRS FR-02 (one account may hold several roles) and FR-03 (one account may belong to several AMAPs). Section 2.2 of the SRS gives the example of a producer who is a co-producer of another AMAP, so roles are stored per AMAP: each user document has `memberships: [{amap_id, roles: [...]}]`, and AMAP names are in the `amaps` collection.

A request acts in one AMAP and one role at a time. The interface shows a selector next to the notifications when the user has more than one option, and sends the choice in the headers `X-Amap-Id` and `X-Role`. The backend (`deps.py`, `current_user`) checks it against the memberships and refuses with 403 an AMAP or role the user does not hold; without headers it uses the first AMAP and its first role. Why this design: the story code written before this change keeps working, because it still reads a single `user.amap_id` and `user.role`, and a person who is producer and co-producer sees only the screens of the role chosen, as decided for role-based access (NFR-S-04).

To query users, do not filter on `amap_id`/`role` of the user document; use the helpers in `deps.py`: `members_filter(amap_id, role)` (for example `db.users.find(members_filter(user.amap_id, Role.producer))`) and `roles_in(user_doc, amap_id)`. For the transition, the seed still writes the old fields `amap_id` and `role` with the first membership; they will be removed once every story uses the helpers.
3. Frontend: in `frontend/src/App.tsx`, swap `<Placeholder module={m} />` for the real page of the module. Navigation, dashboard card and role protection already come from `frontend/src/lib/modules.ts`.
4. Use the helpers `api()` (`lib/api.ts`) and `useAuth()` (`lib/auth.tsx`); reuse the CSS classes `glass`, `btn`, `field`, `grid`, `tile`, `badge`.
5. Git: one branch per story, merge after cross review (meeting decision).

| Story | Backend file | Route | Owner (proposal) | Role |
|---|---|---|---|---|
| S1-US1 | `routers/catalogue.py` | `/catalogue` | Bendik | Producer |
| S1-US2 | `routers/periods.py` | `/periods` | Rodrigo | AMAP manager |
| S1-US3 | `routers/offers.py` | `/offers` | Joana | Producer |
| S1-US4 | `routers/subscriptions.py` | `/subscriptions` | Rodrigo | Co-producer |
| S1-US5 | `routers/billing.py` | `/billing` | Rodrigo | AMAP manager |
| S1-US6 | `routers/deliveries.py` | `/deliveries` | Bendik | Producer |
| S1-US7 | `routers/kpis.py` | `/kpis` | Bendik | AMAP manager |

## What is not done yet

- The Enabler is minimal: login, `/me`, several AMAPs and roles per account with a selector of the active one. Registration, password reset and AMAP management are still to be built by Joana.
- Product images go in the GitHub repository (meeting clarification); the folder and serving are to be defined with S1-US1.
- No CI. The frontend build (`npm run build`) and the backend tests are run by hand.

## Product catalogue (US1)

US6 delivery recording is also implemented. See the [delivery contract](../docs/sprint1/us6-delivery-contract.en.md) for US4's required allocation documents, API, browser demo and verification. An empty delivery list is expected until allocations exist; no shared database is seeded automatically.

Producers can now create, edit and list simple/composite products and upload photographs. See the [US1/US3 contract](../docs/sprint1/us1-us3-contract.en.md) for the API, decisions, image persistence and validation commands. Backend development/test dependencies: `pip install -r requirements-dev.txt`. US3 and the revised account model remain separate work.

## Management KPIs (US7)

Coordinators can select a period in Indicators to inspect delivered/subscribed values, distinct-member averages and missing-delivery coverage. See the [KPI contract](../docs/sprint1/us7-kpi-contract.en.md) for formulas and tests. The opt-in `python tests/atlas_bendik.py --browser` verifies US1/US6/US7 against the isolated Atlas test database and cleans up its own fixtures. Never commit `.env`.
