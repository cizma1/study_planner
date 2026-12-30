# Tech Stack

## Stack

| Part | Choice |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy, Pydantic, Alembic, pwdlib (Argon2), PyJWT, pytest |
| Frontend | React with Vite, React Router, Zustand, plain JavaScript and plain CSS |
| Database | PostgreSQL, installed locally for development |
| Automation | n8n |
| Agent access | MCP server in Python |
| Delivery | GitHub Actions, Terraform |

## Repository layout

```text
backend/            FastAPI app, migrations, seed script and tests
frontend/           React app
mcp_server/         MCP server
n8n/                Exported workflows
infra/              Terraform
.github/workflows/  CI and deployment
specs/              Mission, tech stack and roadmap
README.md           Setup, tests, MCP connection and live URL
```

Create each folder in the phase that needs it.

## Backend rules

- Return JSON with meaningful HTTP status codes.
- Validate all input with Pydantic. A 422 response never repeats the submitted values, because they can include a password.
- Allow CORS only for the origins listed in configuration.

## Frontend rules

- All API calls live in `frontend/src/services/api.js`. Components and stores never call `fetch` directly.
- Zustand holds shared state.
- Every request has a visible loading state and error state.
- Design for phone width first, then widen.

## Database rules

- Change the schema only through Alembic migrations, never with `create_all`.
- Run tests against a separate PostgreSQL database, never the development one.

## Data model

| Table | Main columns | Relationships |
|---|---|---|
| `users` | `email` (unique), `password_hash`, `token_version` | Has many subjects, tasks and tags |
| `subjects` | `user_id`, `name`, `professor`, `exam_date` | One subject has many tasks |
| `tasks` | `user_id`, `subject_id`, `title`, `due_date`, `notes`, `status` | Belongs to one subject; has many study sessions |
| `tags` | `user_id`, `name`, `color` | Many-to-many with tasks |
| `task_tags` | `task_id`, `tag_id` | Joins tasks and tags |
| `study_sessions` | `task_id`, `studied_on`, `minutes` | Belongs to one task, and so to that task's user |

- Every table except `task_tags` also has an integer `id` and `created_at`. `tasks` has `updated_at` too.
- Subject names and tag names are unique per user.
- `status` is `pending` (default), `in_progress` or `completed`.
- A subject's `professor` and `exam_date` are optional.
- A tag's `color` is required: `#` followed by six hex digits, `#3B82F6` by default. The database checks the format.
- A study session's `minutes` must be above 0. The API also limits them to 1,440 and refuses dates in the future.
- Column types, constraints and delete rules are in the [database schema spec](2026-12-27-database-schema/requirements.md).

## Authentication

- Store passwords only as Argon2 hashes, using `pwdlib`.
- A new password needs 8 to 128 characters, with at least one uppercase letter, lowercase letter, number and special character. These rules apply only when registering, never at login. Details are in the [authentication spec](2026-12-28-authentication/requirements.md).
- Login returns a signed token that lasts 24 hours and is not renewed, which clients send as a Bearer header. This avoids cross-site cookie problems if the frontend and API are hosted on different domains.
- The token carries the user's `token_version`. Logging out increases it, which ends all of that user's sessions, on every device.
- The frontend keeps the token in localStorage. Scripts can read it there, so never render user content as raw HTML.
- Because of that logout rule, the MCP server and n8n log in again when they receive a 401.
- Filter every query by the current user. Another user's record returns 404.

## API

All paths start with `/api`. Everything except health, register and login requires a token.

| Endpoint | Success | Errors |
|---|---|---|
| `GET /health` | 200 | 503 if the database is down |
| `POST /auth/register` | 201 | 409 if the email is taken, 422 |
| `POST /auth/login` | 200 | 401, 422 |
| `POST /auth/logout` | 204 | 401 |
| `GET /auth/me` | 200 | 401 |
| `GET /subjects`, `/tags` | 200 | 401 |
| `GET /tasks`, optionally `?status=` | 200 | 401, 422 for an unknown status |
| `POST /subjects`, `/tags` | 201 | 401, 409, 422 |
| `POST /tasks` | 201 | 401, 404, 422 |
| `GET /subjects/{id}`, `/tags/{id}`, `/tasks/{id}` | 200 | 401, 404, 422 |
| `PATCH /subjects/{id}`, `/tags/{id}` | 200 | 401, 404, 409, 422 |
| `PATCH /tasks/{id}` | 200 | 401, 404, 422 |
| `DELETE /subjects/{id}` | 204 | 401, 404, 409, 422 |
| `DELETE /tags/{id}`, `/tasks/{id}` | 204 | 401, 404, 422 |
| `GET /tasks/{id}/sessions` | 200 | 401, 404, 422 |
| `POST /tasks/{id}/sessions` | 201 | 401, 404, 422 |
| `DELETE /sessions/{id}` | 204 | 401, 404, 422 |
| `GET /tasks/due-soon` | 200 | 401, 422 |
| `POST /ask` | 200 with the answer and its sources | 401, 422, 502 if the LLM fails |

- 409 means a duplicate subject or tag name, or deleting a subject that still has tasks.
- 404 also covers creating or editing a task with a subject or tag that is not the user's.
- 422 also covers an ID that is not a valid number, and unknown fields in the request body.
- A task is returned with its full subject and tags. Clients save them by sending `subject_id` and `tag_ids`.
- `PATCH` changes only the fields sent. `null` clears an optional field, and `tag_ids` replaces the whole list.
- Field rules, length limits and list order are in the [core backend spec](2026-12-30-core-backend/requirements.md).

## Integrations

### RAG

- Retrieval uses PostgreSQL full-text search over a generated column covering each task's title and notes. PostgreSQL keeps it up to date, so there is no sync job.
- Match any significant word in the question, then rank the results.
- The LLM answers only from the retrieved tasks, and the response lists them as sources.
- If nothing matches, say so without calling the LLM.

### MCP

- The server calls the REST API and never the database directly.
- Tools: `list_tasks`, `create_task` and `update_task_status` in phase 7; `ask` in phase 8.

### n8n

- A scheduled workflow logs in, calls `/api/tasks/due-soon` and sends the summary.
- The exported JSON is committed to `n8n/` without credentials.

## Configuration and secrets

- Real values live only in git-ignored `.env` files, CI secrets and host settings.
- Commit `.env.example` files with placeholders:
  - `backend/.env.example`: `DATABASE_URL`, `TEST_DATABASE_URL`, `CORS_ORIGINS`, and `SECRET_KEY` (at least 32 characters; the app refuses to start without it)
  - `frontend/.env.example`: `VITE_API_URL`
- `VITE_` values are visible in the browser, so never put a secret in one.
- Keep Terraform state out of git, because it can contain secrets.

## CI and deployment

- From phase 1, GitHub Actions runs the backend tests and builds the frontend on every pull request. Tests run against PostgreSQL.
- From phase 9, every merge to main runs migrations, deploys, then checks `/api/health`. A failed check fails the run.

## Running locally

The README must take a new developer from a fresh clone to a running app: create the databases, copy the `.env.example` files, install dependencies, run migrations, load seed data, and start the backend and frontend. Update it in any phase that changes setup.

## Decided later

| Choice | Phase | Constraint |
|---|---|---|
| n8n delivery channel | 6 | None yet |
| LLM provider | 8 | None yet |
| Hosting provider | 9 | Free, supports Terraform and PostgreSQL |
