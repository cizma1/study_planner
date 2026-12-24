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

The repository holds only specs so far; there is no application code. The sections below describe the agreed design, not existing files. Update this file as phases land.

## Working through the roadmap

- Build only the current phase, and nothing a later phase needs. Do not over-engineer.
- Each phase needs its own branch, at least one merged pull request and tests for its backend logic. The project requires at least 10 merged pull requests.
- Tick a roadmap or mission checkbox only after verifying it. Do not start the next phase until the current "Done when" is true.
- Update the README when setup changes.
- The n8n delivery channel, LLM provider and hosting provider are deliberately undecided. Ask the user when their phase starts. Hosting must be free.

## Commands

None exist yet. When phase 1 adds the backend and frontend, record here the verified commands to run each app, run all tests, run a single test and build the frontend. Add migration and seed commands in phase 2.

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

- Schema changes go only through Alembic, never `create_all`.
- Tests use a separate PostgreSQL database (`TEST_DATABASE_URL`), never the development one.
- PostgreSQL is installed locally; do not add Docker for it.
- All frontend API calls live in `frontend/src/services/api.js`; components and stores never call `fetch` directly.
- The frontend uses plain JavaScript and plain CSS, without TypeScript or a UI library.
- Every request in the UI has visible loading and error states. Design for phone width first.
