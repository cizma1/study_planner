# Database Schema: Plan

Work through the groups in order, with one local commit per group from group 2 onwards. The tables and rules are in [requirements.md](requirements.md).

## 1. Local databases

1.1. Check again that the `users` and `tasks` tables from the earlier app are empty in `study_planner` and `study_planner_test`. Stop and ask if any rows are found.

1.2. Drop and recreate both databases.

**Check:** both databases exist and have no tables.

## 2. Models

2.1. Add Alembic and `pwdlib` with Argon2 to `backend/requirements.txt`, with pinned versions.

2.2. Add `backend/app/models.py` with a base class that sets a naming convention for constraints.

2.3. Add the six tables, including `subjects.professor`, `subjects.exam_date`, and `tags.color` with its default and format check.

2.4. Add the relationships, with `task_tags` linking tasks and tags, and the delete rules.

**Check:** the models import without errors.

## 3. Migration

3.1. Create `backend/alembic.ini` and `backend/migrations/`. Take the database address from `settings` in `app/config.py`, never from `alembic.ini`.

3.2. Generate the initial migration, then review it by hand: check constraints, defaults, indexes, delete rules and the downgrade.

**Check:** upgrading, downgrading and upgrading again all work on the development database.

## 4. Test setup

4.1. Extend `backend/tests/conftest.py`: rebuild the test database's schema once per run through the migrations.

4.2. Add a database session fixture that undoes its changes after each test.

4.3. Keep the guard that stops the tests from using the development database. It must run before anything is rebuilt.

**Check:** the existing health and CORS tests still pass.

## 5. Schema tests

5.1. Add `backend/tests/test_migrations.py`.

5.2. Add `backend/tests/test_models.py`, covering defaults, constraints, relationships and delete rules.

**Check:** every schema test listed in [validation.md](validation.md) passes.

## 6. Seed script

6.1. Add `backend/app/security.py` with functions to hash and verify a password.

6.2. Add `backend/app/seed.py`, run with `python -m app.seed`.

6.3. Add `backend/tests/test_seed.py`.

**Check:** running the script twice on the development database adds the data only once.

## 7. Documentation

7.1. Update the README: migrating, seeding and the demo logins.

7.2. Update `CLAUDE.md`: the current state, and commands for migrating, creating a migration and seeding.

7.3. Work through [validation.md](validation.md), then tick the phase 2 items in `specs/roadmap.md`.

**Check:** the README works when followed from a fresh clone.

CI needs no new job, because pytest runs the migrations.
