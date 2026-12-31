# Core Backend: Requirements

## Context

This feature is [phase 4 of the roadmap](../roadmap.md). The tables exist since phase 2 and the login check since phase 3, but the API has no way to reach a user's data. This phase adds the endpoints for subjects, tags, tasks and study sessions. The pages (phase 5), n8n (phase 6) and the MCP server (phase 7) all build on them.

It follows the [mission](../mission.md) and [tech stack](../tech-stack.md).

## In scope

- Endpoints for subjects, tags, tasks and study sessions
- Assigning tags to tasks
- Filtering tasks by status
- Ownership rules for every record
- Tests, README and `CLAUDE.md` updates

## Out of scope

- Any page (phase 5)
- `/tasks/due-soon` (phase 6) and search (phase 8)
- Editing a study session; delete it and add a new one
- Other filters, sorting options and paging
- Study time totals
- Schema changes; no migration is needed

## Endpoints

All paths start with `/api`. All of them return 401 without a valid token.

| Endpoint | Success | Errors |
|---|---|---|
| `GET /subjects`, `/tags` | 200 | |
| `GET /tasks`, optionally `?status=pending` | 200 | 422 for an unknown status |
| `POST /subjects`, `/tags` | 201 | 409 for a duplicate name, 422 |
| `POST /tasks` | 201 | 404 if the subject or a tag is not found, 422 |
| `GET /subjects/{id}`, `/tags/{id}`, `/tasks/{id}` | 200 | 404, 422 |
| `PATCH /subjects/{id}`, `/tags/{id}` | 200 | 404, 409 for a duplicate name, 422 |
| `PATCH /tasks/{id}` | 200 | 404 if the task, subject or a tag is not found, 422 |
| `DELETE /subjects/{id}` | 204 | 404, 409 if it still has tasks, 422 |
| `DELETE /tags/{id}`, `/tasks/{id}` | 204 | 404, 422 |
| `GET /tasks/{id}/sessions` | 200 | 404, 422 |
| `POST /tasks/{id}/sessions` | 201 | 404, 422 |
| `DELETE /sessions/{id}` | 204 | 404, 422 |

## Fields

| Record | Sent | Returned |
|---|---|---|
| Subject | `name`; optional `professor`, `exam_date` | The same, plus `id` and `created_at` |
| Tag | `name`; optional `color`, `#3B82F6` by default | The same, plus `id` and `created_at` |
| Task | `title`, `subject_id`; optional `due_date`, `notes`, `status`, `tag_ids` | `id`, `title`, `subject`, `due_date`, `notes`, `status`, `tags`, `created_at`, `updated_at` |
| Study session | `studied_on`, `minutes` | The same, plus `id`, `task_id` and `created_at` |

A returned task contains its whole subject and tags, in the same form as their own endpoints return them. Its tags are sorted by name.

## Validation

| Field | Rule |
|---|---|
| Subject `name`, tag `name` | Required, 1 to 100 characters, unique per user |
| `professor` | Optional, up to 100 characters |
| `color` | `#` followed by six hex digits |
| `title` | Required, 1 to 200 characters |
| `notes` | Optional, up to 10,000 characters |
| `status` | `pending` (default), `in_progress` or `completed` |
| `minutes` | Required, a whole number from 1 to 1,440 (one day) |
| `studied_on` | Required, not in the future |
| `exam_date`, `due_date` | Optional; past dates are allowed |

- Names, titles and professors are trimmed before their length is checked. A blank name or title is refused. A blank professor is saved as `null`.
- Notes are kept exactly as typed.
- Names are case-sensitive, as in the database: "Biology" and "biology" can both exist.
- `studied_on` can be one day after the server's UTC date, because it may already be tomorrow where the student is.
- Text containing a null character is refused. PostgreSQL cannot store one, so it would otherwise cause a 500.
- An ID that is not a whole number, or is too large for the database, gets 422, not 500.
- An unknown field in the request body is refused, so a typo never looks like a successful edit.

## Editing

- `PATCH` changes only the fields that are sent.
- `null` clears an optional field and is refused for a required one.
- `tag_ids` replaces the whole list of tags, and `[]` removes them all. A repeated ID counts once.
- `updated_at` changes on every edit of a task, also when only its tags change.

## Order of lists

| List | Order |
|---|---|
| Subjects, tags | By name |
| Tasks | Earliest due date first; tasks without one last |
| Study sessions | Newest first |

Records that are equal in that order are sorted by ID, so a list never changes order between requests.

## Ownership

- Every query is filtered by the current user. A study session belongs to whoever owns its task.
- Another user's record gives exactly the same 404 as one that does not exist. This includes a subject or tag ID sent with a task.
- If any part of a task request is refused, nothing is saved.
- `user_id` is never accepted or returned.

## Decisions

| Decision | Reason |
|---|---|
| A task is returned with its full subject and tags | The task list, n8n and the MCP server can show a task from a single request |
| Future study sessions are refused | A session records time already studied, and this catches mistyped dates |
| Length and minute limits are in the API, not the database | They catch mistakes without a migration, and every client goes through the API |
| The database has the last word on duplicate names and on deleting a subject | Two requests at the same moment cannot get around a check. Its errors become 409 or 404, never 500 |
| No paging | A student has few enough tasks to list them all |
