# Core Backend: Plan

Work through the groups in order. Run each group's check before moving on, and make one local commit per group. The rules and contracts are in [requirements.md](requirements.md).

## 1. Shared rules and subjects

1.1. Add `backend/app/ownership.py` with one function that finds a record of the current user, or raises the 404.

1.2. Add the shared rules to `backend/app/schemas.py`: trimmed text, no null characters, valid IDs, unknown fields refused, and `null` refused for required fields when editing. Add the subject schemas.

1.3. Add `backend/app/routers/subjects.py`, and register it in `backend/app/main.py`. Turn the database's errors for a duplicate name and for a subject with tasks into 409, as `app/routers/auth.py` does for emails.

1.4. Add `backend/tests/test_subjects.py`.

**Check:** all tests pass.

## 2. Tags

2.1. Add the tag schemas and `backend/app/routers/tags.py`, using `DEFAULT_TAG_COLOR` from `app/models.py`.

2.2. Add `backend/tests/test_tags.py`.

**Check:** all tests pass.

## 3. Tasks

3.1. Add the task schemas, using `TASK_STATUSES` from `app/models.py`.

3.2. Add `backend/app/routers/tasks.py` with the status filter. Load each list's subjects and tags in a fixed number of queries, however many tasks there are.

3.3. Check that the subject and every tag belong to the user before saving anything. If one is deleted at the same moment, return 404.

3.4. Add `backend/tests/test_tasks.py`.

**Check:** all tests pass.

## 4. Study sessions

4.1. Add the study session schemas and `backend/app/routers/study_sessions.py`. Check ownership through the task.

4.2. Add `backend/tests/test_study_sessions.py`.

**Check:** all tests pass.

## 5. Ownership and login on every endpoint

5.1. Add `backend/tests/test_ownership.py`. It calls every endpoint of this phase without a token, and every one that takes an ID with another user's record.

5.2. Make it compare its list with the app's real routes, so it fails if an endpoint is added later without these checks.

**Check:** all tests pass. Removing the ownership filter for a moment makes the new tests fail.

## 6. Live check and documentation

6.1. Go through the manual checks in [validation.md](validation.md) against a running backend with seeded data, and fix what fails. Use a temporary database, so the development data stays unchanged.

6.2. Update the README: how to try the API at `/docs`.

6.3. Update `CLAUDE.md`: the current state, and the ownership function and shared schema rules that later endpoints must use.

6.4. Tick the automated and review items in [validation.md](validation.md), and the phase 4 items in `specs/roadmap.md`. Leave the manual checks for the user.

**Check:** all tests pass, and the new README steps work as written.
