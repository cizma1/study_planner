# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Read first

Read specs/mission.md, specs/tech-stack.md and specs/roadmap.md before any work.

- `specs/mission.md`: scope, principles and the definition-of-done checklist
- `specs/tech-stack.md`: data model, API contract with status codes, auth, integrations and configuration
- `specs/roadmap.md`: ten phases, done in order

The specs are the source of truth. If a task conflicts with them, raise it and update the spec in the same pull request rather than letting the code drift.

## Git: never push

Never run git push or gh pr create. The user does all pushing and PRs.

## Current state

Phases 1 to 4 are built: a health endpoint and status page, CI, the database schema with migrations and seed data, register, log in and log out, and the endpoints for subjects, tags, tasks and study sessions. There are no pages for those yet. The sections below also describe parts that later phases will add. Update this file as phases land.

Each feature has its own spec in `specs/YYYY-MM-DD-feature-name/`: `requirements.md`, `plan.md` and `validation.md`.

## Working through the roadmap

- Build only the current phase, and nothing a later phase needs. Do not over-engineer.
- Each phase needs its own branch, at least one merged pull request and tests for its backend logic. The project requires at least 10 merged pull requests.
- Tick a roadmap or mission checkbox only after verifying it. Do not start the next phase until the current "Done when" is true.
- Update the README when setup changes.
- The n8n delivery channel, LLM provider and hosting provider are deliberately undecided. Ask the user when their phase starts. Hosting must be free.

## Commands

Setup is in `README.md`. Run backend commands from `backend/` and frontend commands from `frontend/`.

```sh
# backend/
.venv/bin/uvicorn app.main:app --reload             # run on port 8000
.venv/bin/pytest                                    # all tests
.venv/bin/pytest tests/test_health.py::test_health_ok   # one test
.venv/bin/alembic upgrade head                      # apply migrations
.venv/bin/alembic revision --autogenerate --rev-id 0002 -m "add something"  # new migration; use the next number
.venv/bin/alembic check                             # do the models match the migrations?
.venv/bin/python -m app.seed                        # demo data, local database only

# frontend/
npm run dev                                         # run on port 5173
npm run build                                       # production build
```

There is no linter and there are no frontend tests, by choice. Review every generated migration by hand.

## Architecture

```text
React UI ───┐
MCP server ─┼─> FastAPI (/api) ─> PostgreSQL
n8n ────────┘         └─> LLM (ask only)
```

- **The API is the only way to the data.** Validation and ownership rules live there once; the MCP server and n8n never touch the database.
- **Ownership:** filter every query by the current user. Another user's record returns 404, not 403. This includes subject and tag ids sent when saving a task.
- **Logout works on the server:** tokens carry `users.token_version`, and logging out increases it, which ends all of that user's sessions. The MCP server and n8n must log in again on a 401.
- **Ask has no sync job or vector store:** it searches a generated PostgreSQL full-text column on `tasks`, and the LLM answers only from the tasks found. With no match, the LLM is not called.

## Project-specific rules

- Protect an endpoint by adding a `user: CurrentUser` parameter, from `app/dependencies.py`. In tests, `add_user(email)` returns a user and the headers that log them in.
- Find a user's record with `get_owned` from `app/ownership.py`, and pass `lock=True` before changing or deleting it. A new endpoint must be added to the lists in `tests/test_ownership.py`, or that test fails.
- Save records with `save` from `app/database.py`. It turns broken constraints into 409 or 404, and builds the response before committing, because another request could delete the record right after.
- Request schemas extend `RequestBody`, which refuses unknown fields. In the `...Update` classes, `field: Type = None` can be left out but refuses `null`; save only the fields sent, with `model_dump(exclude_unset=True)`.
- Password rules live in `PASSWORD_RULES` in `app/schemas.py` and apply only to registering, never to login; the demo password breaks them on purpose. The frontend only describes them, in `PasswordRules.jsx`, and marks the codes the backend returns.
- 422 responses never repeat submitted values. A handler in `app/main.py` removes them.
- `services/api.js` adds the token to every request. On a 401 it tells `store/authStore.js`, which logs the user out. Put pages that need a login under `LoggedInOnly` in `App.jsx`.
- The token is in localStorage, so never render user content as raw HTML.
- Schema changes go only through Alembic, never `create_all`.
- Tests use a separate PostgreSQL database (`TEST_DATABASE_URL`), never the development one. `tests/conftest.py` erases it on every run and rebuilds it through the migrations; the `db` and `client` fixtures undo each test's changes.
- The database handles deletes with `ON DELETE`, so relationships use `passive_deletes`. `tasks.subject_id` is `NO ACTION`, not `RESTRICT`, so that deleting a user works.
- PostgreSQL is installed locally; do not add Docker for it.
- All frontend API calls live in `frontend/src/services/api.js`; components and stores never call `fetch` directly.
- The frontend uses plain JavaScript and plain CSS, without TypeScript or a UI library.
- Every request in the UI has visible loading and error states. Design for phone width first.
