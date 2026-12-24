# Skeleton: Plan

Work through the groups in order, with one local commit per group. The scope and contracts are in [requirements.md](requirements.md).

## 1. Backend base

1.1. Create `backend/requirements.txt` (FastAPI, Uvicorn, SQLAlchemy, psycopg, pydantic-settings) and `backend/requirements-dev.txt` (adds pytest and httpx2), with pinned versions.

1.2. Create `backend/.env.example`.

1.3. Add `backend/app/config.py`: settings loaded from `.env`, with `CORS_ORIGINS` split into a list.

1.4. Add `backend/app/database.py`: engine with a connection timeout and a check for stale connections, plus a session dependency.

1.5. Add `backend/app/main.py`: the FastAPI app with CORS.

**Check:** the server starts and `/docs` loads.

## 2. Health endpoint and tests

2.1. Add `backend/app/routers/health.py` and register it under `/api`.

2.2. Add `backend/tests/conftest.py`: a test client that uses `TEST_DATABASE_URL`, and stops the run if it is missing or equals `DATABASE_URL`.

2.3. Add `backend/tests/test_health.py` with the tests listed in [validation.md](validation.md).

**Check:** all tests pass locally.

## 3. Frontend base

3.1. Create a minimal React app with Vite in `frontend/`, without the template's demo content or ESLint, and commit `package-lock.json`.

3.2. Add Zustand.

3.3. Create `frontend/.env.example`.

3.4. Add mobile-first base styles in `frontend/src/index.css`.

**Check:** `npm run dev` and `npm run build` both work.

## 4. Health page

4.1. Add `frontend/src/services/api.js`: the base URL, one shared request function and `getHealth()`. A 503 must be told apart from no response.

4.2. Add `frontend/src/store/healthStore.js`: the current state and an action that loads it.

4.3. Show the four states and the retry button in `frontend/src/App.jsx`.

**Check:** the page shows "healthy" against the running backend.

## 5. CI

5.1. Add `.github/workflows/ci.yml`, triggered by every pull request.

5.2. Backend job: start a PostgreSQL service, install the requirements and run pytest. Use throwaway database credentials that exist only inside the job.

5.3. Frontend job: run `npm ci` and `npm run build`.

**Check:** the workflow file is valid YAML and each command in it works locally. The real run happens when the pull request is opened.

## 6. Documentation

6.1. Expand `README.md`: prerequisites, creating the databases, `.env` files, installing, running both apps and running the tests.

6.2. Update `CLAUDE.md`: the current state, and verified commands for running each app, all tests, a single test and the build.

6.3. Work through [validation.md](validation.md), then tick the finished phase 1 items in `specs/roadmap.md`. The CI item is ticked only after CI passes on the pull request.

**Check:** the README works when followed from a fresh clone.
