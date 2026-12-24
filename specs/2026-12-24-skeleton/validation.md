# Skeleton: Validation

The pull request can be merged when every box is ticked. Expected behavior is defined in [requirements.md](requirements.md).

## Automated tests

Run with pytest against the test database.

- [x] Health returns 200 and the exact body when the database is reachable
- [x] Health returns 503 and the exact body when the database is unreachable
- [x] The 503 response contains no connection details
- [x] An allowed origin receives the CORS header
- [x] An origin that is not listed does not receive it

## CI

- [ ] The backend job passes on the pull request
- [ ] The frontend job passes on the pull request

## Manual checks

- [x] Following the README from a fresh clone gives a running app
- [x] The page shows the loading state (slow the network in the browser's developer tools)
- [x] The page shows the healthy state
- [x] With the backend stopped, the page shows "unreachable", and retry works once it is running again
- [x] With PostgreSQL stopped, health returns 503 within a few seconds and the page shows "database down"
- [x] After PostgreSQL restarts, retry shows "healthy" without restarting the backend
- [x] The backend starts while PostgreSQL is stopped
- [x] At 375 px width, the page is readable with no sideways scrolling

The checks that stop PostgreSQL ran against a temporary server on another port, so the main one was not interrupted.

## Review

- [x] No `.env` file or secret is tracked: `git ls-files | grep -F .env` lists only the two `.env.example` files
- [x] `fetch(` appears only in `services/api.js`: `grep -rnF "fetch(" frontend/src`
- [x] Nothing listed as out of scope was added
- [x] The commands in `README.md` and `CLAUDE.md` have been run and work

## Phase 1 is complete when

- [x] The backend, React app and PostgreSQL run locally
- [x] Health returns 200, or 503 with the database stopped
- [ ] CI passes
- [ ] Every phase 1 item in the [roadmap](../roadmap.md) is ticked
