# Database Schema: Requirements

## Context

This feature is [phase 2 of the roadmap](../roadmap.md). The skeleton connects to PostgreSQL but has no tables. This phase creates all of them through migrations, so login (phase 3) and the API (phase 4) have something to build on.

It follows the [mission](../mission.md) and [tech stack](../tech-stack.md).

## In scope

- Alembic, configured from the existing backend settings
- SQLAlchemy models for six tables
- One initial migration that creates them
- A seed script with demo data
- Tests for the migration, models and seed script
- README and `CLAUDE.md` commands for migrating and seeding

## Out of scope

- API endpoints and Pydantic schemas (phase 4)
- Register, log in and log out (phase 3)
- Any UI (phases 3 and 5)
- The full-text search column (phase 8)

## Tables

Every table except `task_tags` has an integer `id` and a `created_at` timestamp set by the database.

### `users`

| Column | Type | Rules |
|---|---|---|
| `email` | Text | Required, unique, lowercase |
| `password_hash` | Text | Required |
| `token_version` | Integer | Required, 0 by default |

### `subjects`

| Column | Type | Rules |
|---|---|---|
| `user_id` | Link to `users` | Required |
| `name` | Text | Required, not blank, unique per user |
| `professor` | Text | Optional |
| `exam_date` | Date | Optional, no time |

### `tasks`

| Column | Type | Rules |
|---|---|---|
| `user_id` | Link to `users` | Required |
| `subject_id` | Link to `subjects` | Required |
| `title` | Text | Required, not blank |
| `due_date` | Date | Optional, no time |
| `notes` | Text | Optional |
| `status` | Text | Required; `pending` (default), `in_progress` or `completed` |
| `updated_at` | Timestamp | Set on creation and on every edit |

### `tags`

| Column | Type | Rules |
|---|---|---|
| `user_id` | Link to `users` | Required |
| `name` | Text | Required, not blank, unique per user |
| `color` | Text | Required, `#3B82F6` by default, `#` followed by six hex digits |

### `task_tags`

| Column | Type | Rules |
|---|---|---|
| `task_id` | Link to `tasks` | Part of the primary key |
| `tag_id` | Link to `tags` | Part of the primary key |

The two columns form the primary key together, so a tag is on a task at most once.

### `study_sessions`

| Column | Type | Rules |
|---|---|---|
| `task_id` | Link to `tasks` | Required |
| `studied_on` | Date | Required, no time |
| `minutes` | Integer | Required, above 0 |

A session belongs to whoever owns its task, so it has no `user_id`.

## Relationships

- **One-to-many:** user to subjects, tasks and tags; subject to tasks; task to study sessions
- **Many-to-many:** tasks to tags, through `task_tags`

Foreign keys are indexed.

## Deleting

| Deleted | Result |
|---|---|
| User | All of their data is deleted |
| Task | Its study sessions and tag links are deleted |
| Tag | Its links are deleted; the tasks stay |
| Subject with tasks | Refused |
| Subject without tasks | Deleted |

## Decisions

| Decision | Reason |
|---|---|
| Six tables, including `study_sessions` | The project needs at least five, and a reviewer may not count the join table |
| Integer IDs | Easy to read, test and use from an agent; ownership checks protect other users' records |
| Status is text with a check constraint, not a PostgreSQL enum | Adding a value later is a simple migration |
| Tag color is checked and given its default in the database | The rule holds however a tag is added. Upper and lower case digits are accepted; short forms such as `#FFF`, color names and transparency are not |
| `NO ACTION` on `tasks.subject_id`, not `RESTRICT` | Both refuse to delete a subject with tasks, but `RESTRICT` can block deleting a user together with their subjects and tasks |
| The API checks that a task's subject and tags belong to the same user | Keeps the tables simple; the rule is built and tested in phase 4 |
| Argon2 hashing through `pwdlib`, in `backend/app/security.py` | The seed needs real hashes so demo users can log in from phase 3, which reuses the same code |
| Drop and recreate the local databases | They hold empty tables from an earlier app that clash with the first migration |

## Seed data

- Two demo users, so ownership can be checked by hand. The README lists their logins.
- Each has subjects with and without a professor and exam date, tags in different colors, tasks in every status, and study sessions.
- It runs in one transaction. A demo user that already exists is skipped, so edits are never overwritten.
- It refuses to run unless the database is on this machine, because the demo passwords are public.
