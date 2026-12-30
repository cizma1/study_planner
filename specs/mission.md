# Mission

## Purpose

Study Planner gives students one place to track their study tasks and ask questions about their own study notes.

## Users

Students with their own account. Each user sees and changes only their own data.

## Core features

- Register, log in and log out.
- Create, view, edit and delete subjects, tasks and tags.
- Log the time you study on a task.
- Move a task between `pending`, `in_progress` and `completed`.
- Ask a question and get an answer based on your tasks and notes, with its sources shown.

### What a task holds

| Field | Rule |
|---|---|
| Title | Required |
| Subject | Required; one of the user's subjects |
| Due date | Optional; a date with no time |
| Notes | Optional |
| Status | `pending` by default |
| Tags | Optional; any number of the user's tags |

A subject that still has tasks cannot be deleted.

### What a subject holds

| Field | Rule |
|---|---|
| Name | Required; unique among the user's subjects |
| Professor | Optional |
| Exam date | Optional; a date with no time |

### What a tag holds

| Field | Rule |
|---|---|
| Name | Required; unique among the user's tags |
| Color | Required; a hex value such as `#3B82F6`, which is the default |

### What a study session holds

| Field | Rule |
|---|---|
| Task | Required; one of the user's tasks |
| Date | Required; a date with no time, not in the future |
| Minutes | Required; 1 to 1,440 (one day) |

## Integrations

- **n8n:** a scheduled daily summary of tasks due soon.
- **MCP:** a server that lets an agent, such as Claude Code, work with tasks and ask questions.

## Principles

- Do not over-engineer. Build what the current phase needs and nothing more.
- Keep the UI clean, functional and mobile-first.
- PostgreSQL is the only source of truth.
- The API owns validation and access rules. The UI, MCP server and n8n all go through it.

## Out of scope

Password reset, social login, file uploads, collaboration and calendar sync.

## Definition of done

Phase numbers refer to [roadmap.md](roadmap.md).

- [x] At least 5 tables, users included, with a one-to-many and a many-to-many relationship; RAG-only tables do not count (phase 2)
- [ ] All schema changes go through migrations (phase 2 onwards)
- [x] Register, log in and log out work, with hashed passwords (phase 3)
- [ ] Endpoints and pages are protected (phases 3 to 5)
- [ ] Main entities have full, validated CRUD from the React UI through the API to PostgreSQL (phases 4 and 5)
- [ ] At least one n8n workflow is connected to the app, with its export in the repository (phase 6)
- [ ] The MCP server has at least 3 tools, at least one of them a write, shown working from an agent (phase 7)
- [ ] The ask feature answers from the app's data and shows its sources (phase 8)
- [ ] The app is live on a public URL, with its infrastructure in Terraform (phase 9)
- [ ] CI runs the tests on every pull request (phase 1 onwards)
- [ ] CI deploys every merge to main, then checks a health endpoint (phase 9)
- [ ] No secret is in git (every phase)
- [ ] At least 10 pull requests are merged, at least one per phase (every phase)
- [ ] The backend logic of every phase has unit tests, and all tests pass in CI (every phase)
- [ ] The README has the live URL and explains how to run the app locally, run the tests and connect the MCP server (phase 10)
