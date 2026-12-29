# Authentication: Plan

Work through the groups in order. Run each group's check before moving on, and make one local commit per group. The rules and contracts are in [requirements.md](requirements.md).

## 1. Settings and tokens

1.1. Add `PyJWT` and `email-validator` to `backend/requirements.txt`, with pinned versions.

1.2. Add `SECRET_KEY` to `backend/app/config.py` with its length rule, to `backend/.env.example` as a placeholder, and to `.github/workflows/ci.yml` as a throwaway value. Add a generated key to the local `backend/.env`.

1.3. Add functions to create and read a token to the existing `backend/app/security.py`.

1.4. Add `backend/tests/test_config.py` and `backend/tests/test_security.py`.

**Check:** all tests pass, and the app refuses to start with the placeholder key.

## 2. Register and log in

2.1. Add `backend/app/schemas.py`. The password rules belong to the register request only; the login request just requires a password.

2.2. Add the handler that removes `input` from 422 responses in `backend/app/main.py`.

2.3. Add `backend/app/routers/auth.py` with register and login. If two requests register the same email at once, the second gets a 409, not a 500.

2.4. Add `backend/tests/test_register.py`, with a test for each password rule, and `backend/tests/test_login.py`, including the demo users from `app/seed.py`.

**Check:** all tests pass, and a demo user can log in to the running backend.

## 3. Current user and log out

3.1. Add `backend/app/dependencies.py` with the reusable `CurrentUser`.

3.2. Add `/auth/me` and `/auth/logout`.

3.3. Add `backend/tests/test_current_user.py` and `backend/tests/test_logout.py`.

**Check:** all tests pass, and a token stops working after logout.

## 4. Frontend base

4.1. Add React Router.

4.2. Extend `frontend/src/services/api.js`: send the token, report a 401, and add the four auth calls.

4.3. Add `frontend/src/store/authStore.js`: the token, the user, the current state, and the actions to register, log in, log out and restore a session.

**Check:** `npm run build` works, and `fetch(` still appears only in `services/api.js`.

## 5. Pages

5.1. Move the system status from `App.jsx` to `frontend/src/pages/StatusPage.jsx`.

5.2. Add `LoginPage.jsx`, `RegisterPage.jsx` and `HomePage.jsx` in `frontend/src/pages/`.

5.3. Show the password rules on the register form, and mark the failed ones from the backend's response.

5.4. Set up the routes in `App.jsx`, with guards for logged-in and logged-out pages.

5.5. Add form styles to `frontend/src/index.css`, for phone width first.

**Check:** `npm run build` works, and every page opens in the browser.

## 6. Browser check and documentation

6.1. Go through every flow in [validation.md](validation.md) in a browser at 375 px width, and fix what fails.

6.2. Update the README: `SECRET_KEY`, and logging in with the demo users.

6.3. Update `CLAUDE.md`: the current state, `CurrentUser`, and how the frontend handles a login.

6.4. Tick the automated and review items in [validation.md](validation.md), and the phase 3 items in `specs/roadmap.md`. Leave the manual checks for the user.

**Check:** the README works when followed from a fresh clone.
