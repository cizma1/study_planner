# Database Schema: Validation

The pull request can be merged when every box is ticked. The rules being tested are defined in [requirements.md](requirements.md).

## Automated tests

Run with pytest against the test database.

### Migrations

- [x] They go from empty to latest, back to empty, and to latest again
- [x] The models and the migrated database match

### Defaults

- [x] Task status is `pending`
- [x] Token version is 0
- [x] Tag color is `#3B82F6`
- [x] `created_at` is set, and `updated_at` changes when a task is edited

### Rejected by the database

- [x] A duplicate email, and an email with uppercase letters
- [x] A duplicate subject name or tag name for the same user
- [x] A blank subject name, tag name or task title
- [x] A task without a subject, and a task with an unknown status
- [x] Tag colors: null, `3B82F6`, `#FFF`, `#GGGGGG`, `#3B82F6FF` and `blue`
- [x] The same tag twice on one task
- [x] A study session with zero or negative minutes

### Accepted by the database

- [x] Two users with the same subject name or tag name
- [x] A subject with a professor and exam date, and one without either
- [x] A task without a due date or notes
- [x] Tag colors in upper and lower case, such as `#EF4444` and `#ef4444`

### Relationships and deleting

- [x] One subject has many tasks, and one task has many study sessions
- [x] A task has many tags, and a tag is on many tasks
- [x] Deleting a user deletes all of their data and nobody else's
- [x] Deleting a task deletes its sessions and tag links, but not its tags
- [x] Deleting a tag keeps its tasks
- [x] Deleting a subject with tasks is refused; without tasks it works

### Seed script

- [x] Running it twice gives the same row counts
- [x] Stored passwords are hashes that verify against the demo passwords
- [x] It refuses to run against a database on another machine

### Existing behavior

- [x] The health and CORS tests still pass

## CI

- [ ] The backend job passes on the pull request
- [ ] The frontend job passes on the pull request

## Manual checks

- [ ] Following the README from a fresh clone with empty databases gives a migrated and seeded app
- [ ] `psql` shows the six tables, plus `alembic_version`
- [ ] The app still reports that the backend and database are working

## Review

- [x] `create_all` is not used: `grep -rn create_all backend/app backend/migrations backend/tests` finds nothing
- [x] No `.env` file or secret is tracked; the only passwords in the repository are the public demo password, CI's throwaway login and fake test values
- [x] Nothing listed as out of scope was added
- [x] The new commands in `README.md` and `CLAUDE.md` have been run and work

## Phase 2 is complete when

- [x] An empty database can be migrated and seeded
- [ ] All tests pass in CI
- [x] Every phase 2 item in the [roadmap](../roadmap.md) is ticked
