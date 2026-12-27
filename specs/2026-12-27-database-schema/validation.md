# Database Schema: Validation

The pull request can be merged when every box is ticked. The rules being tested are defined in [requirements.md](requirements.md).

## Automated tests

Run with pytest against the test database.

### Migrations

- [ ] They go from empty to latest, back to empty, and to latest again
- [ ] The models and the migrated database match

### Defaults

- [ ] Task status is `pending`
- [ ] Token version is 0
- [ ] Tag color is `#3B82F6`
- [ ] `created_at` is set, and `updated_at` changes when a task is edited

### Rejected by the database

- [ ] A duplicate email, and an email with uppercase letters
- [ ] A duplicate subject name or tag name for the same user
- [ ] A blank subject name, tag name or task title
- [ ] A task without a subject, and a task with an unknown status
- [ ] Tag colors: null, `3B82F6`, `#FFF`, `#GGGGGG`, `#3B82F6FF` and `blue`
- [ ] The same tag twice on one task
- [ ] A study session with zero or negative minutes

### Accepted by the database

- [ ] Two users with the same subject name or tag name
- [ ] A subject with a professor and exam date, and one without either
- [ ] A task without a due date or notes
- [ ] Tag colors in upper and lower case, such as `#EF4444` and `#ef4444`

### Relationships and deleting

- [ ] One subject has many tasks, and one task has many study sessions
- [ ] A task has many tags, and a tag is on many tasks
- [ ] Deleting a user deletes all of their data and nobody else's
- [ ] Deleting a task deletes its sessions and tag links, but not its tags
- [ ] Deleting a tag keeps its tasks
- [ ] Deleting a subject with tasks is refused; without tasks it works

### Seed script

- [ ] Running it twice gives the same row counts
- [ ] Stored passwords are hashes that verify against the demo passwords
- [ ] It refuses to run against a database on another machine

### Existing behavior

- [ ] The health and CORS tests still pass

## CI

- [ ] The backend job passes on the pull request
- [ ] The frontend job passes on the pull request

## Manual checks

- [ ] Following the README from a fresh clone with empty databases gives a migrated and seeded app
- [ ] `psql` shows the six tables, plus `alembic_version`
- [ ] The app still reports that the backend and database are working

## Review

- [ ] `create_all` is not used: `grep -rn create_all backend/app backend/migrations backend/tests` finds nothing
- [ ] No `.env` file or secret is tracked; the public demo passwords are the only passwords in the repository
- [ ] Nothing listed as out of scope was added
- [ ] The new commands in `README.md` and `CLAUDE.md` have been run and work

## Phase 2 is complete when

- [ ] An empty database can be migrated and seeded
- [ ] All tests pass in CI
- [ ] Every phase 2 item in the [roadmap](../roadmap.md) is ticked
