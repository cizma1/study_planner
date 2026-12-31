# Roadmap

Ten phases, done in order. Each is split into small steps, and the app keeps working after every step.

## Rules for every phase

- Work on a branch and merge at least one pull request. Larger phases can use one per step.
- Test the phase's backend logic. All tests must pass in CI before merging.
- Update the README if setup changed.
- Do not start the next phase until "Done when" is true.

## Phase 1: Constitution and skeleton

- [x] Commit `specs/` and the agent rules in `CLAUDE.md`
- [x] FastAPI app connected to PostgreSQL, with a tested `/api/health` endpoint
- [x] React app that shows the backend's health through `services/api.js`
- [x] `.env.example` files, `.gitignore` and README setup steps
- [x] CI that runs the backend tests and builds the frontend on every pull request

**Done when:** the backend, React app and PostgreSQL run locally, health returns 200 (503 with the database stopped), and CI passes.

## Phase 2: Database schema ✅

- [x] Alembic setup and models for all six tables
- [x] Migration that creates them
- [x] Seed script that is safe to run more than once
- [x] Tests for constraints, defaults and relationships

**Done when:** an empty database can be migrated and seeded, and the tests pass.

## Phase 3: Authentication ✅

- [x] Register and log in endpoints, with hashed passwords and password rules for new accounts
- [x] Log out and `/api/auth/me` endpoints
- [x] Register and login pages
- [x] Protected pages, a log out button and a public status page

**Done when:** a token stops working after logout, protected endpoints return 401 without a valid token, and logged-out visitors are sent to login.

## Phase 4: Core backend ✅

- [x] Subject endpoints, including professor and exam date
- [x] Task endpoints
- [x] Tag endpoints, including color, and assigning tags to tasks
- [x] Study session endpoints
- [x] Filtering tasks by status
- [x] Ownership tests for every entity

**Done when:** all endpoints are validated and tested, and no user can reach another user's data.

## Phase 5: Core frontend

- [ ] Subjects page, including professor and exam date
- [ ] Task list with loading, error and empty states
- [ ] Create, edit and delete a task
- [ ] Change status and filter by it
- [ ] Manage tags and their colors, and assign them to tasks
- [ ] Log and view study time on a task

**Done when:** full CRUD works at phone width and changes survive a refresh.

## Phase 6: Automation (n8n)

- [ ] Choose the delivery channel
- [ ] Tested `/api/tasks/due-soon` endpoint
- [ ] Scheduled workflow that sends the summary
- [ ] Export committed to `n8n/` without credentials, with setup steps

**Done when:** a run against the app delivers the correct tasks.

## Phase 7: MCP server

- [ ] Server that logs in to the API
- [ ] `list_tasks`, `create_task` and `update_task_status` tools, with tests
- [ ] README steps for connecting it

**Done when:** all three tools work from Claude Code.

## Phase 8: RAG

- [ ] Migration adding the full-text column, and tested search
- [ ] Choose the LLM provider
- [ ] `/api/ask` endpoint with sources, tested with a fake LLM
- [ ] Ask page
- [ ] `ask` MCP tool

**Done when:** answers link to their source tasks, and a question with no match says so.

## Phase 9: Deployment and CI/CD

- [ ] Compare current free hosting options, including sleep, expiry and database limits
- [ ] Decide whether to limit login attempts before going live
- [ ] Terraform that creates the hosting
- [ ] First deployment to a public URL
- [ ] Deployment on every merge to main, followed by a health check

If nothing free meets every requirement, stop and decide together before continuing.

**Done when:** the live URL works, a merge goes live, and a failed health check fails the run.

## Phase 10: Final polish

- [ ] Check every page on a phone
- [ ] Run n8n and the MCP server against the live app
- [ ] Complete the README, then follow it from a fresh clone
- [ ] Fix known bugs

**Done when:** every item in the [mission checklist](mission.md#definition-of-done) is met and all checks are green.

## Risks

- **Late deployment:** hosting problems will surface near the end, so leave spare time for phases 9 and 10.
