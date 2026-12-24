# Skeleton: Validation

The pull request can be merged when every box is ticked. Expected behavior is defined in [requirements.md](requirements.md).

## Automated tests

Run with pytest against the test database.

- [ ] Health returns 200 and the exact body when the database is reachable
- [ ] Health returns 503 and the exact body when the database is unreachable
- [ ] The 503 response contains no connection details
- [ ] An allowed origin receives the CORS header
- [ ] An origin that is not listed does not receive it

## CI

- [ ] The backend job passes on the pull request
- [ ] The frontend job passes on the pull request

## Manual checks

- [ ] Following the README from a fresh clone gives a running app
- [ ] The page shows the loading state (slow the network in the browser's developer tools)
- [ ] The page shows the healthy state
- [ ] With the backend stopped, the page shows "unreachable", and retry works once it is running again
- [ ] With PostgreSQL stopped, health returns 503 within a few seconds and the page shows "database down"
- [ ] After PostgreSQL restarts, retry shows "healthy" without restarting the backend
- [ ] The backend starts while PostgreSQL is stopped
- [ ] At 375 px width, the page is readable with no sideways scrolling

The user stops and restarts PostgreSQL, because that affects every database on the machine.

## Review

- [ ] No `.env` file or secret is tracked: `git ls-files | grep -F .env` lists only the two `.env.example` files
- [ ] `fetch(` appears only in `services/api.js`: `grep -rnF "fetch(" frontend/src`
- [ ] Nothing listed as out of scope was added
- [ ] The commands in `README.md` and `CLAUDE.md` have been run and work

## Phase 1 is complete when

- [ ] The backend, React app and PostgreSQL run locally
- [ ] Health returns 200, or 503 with the database stopped
- [ ] CI passes
- [ ] Every phase 1 item in the [roadmap](../roadmap.md) is ticked
