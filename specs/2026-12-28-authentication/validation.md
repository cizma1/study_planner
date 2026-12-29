# Authentication: Validation

The pull request can be merged when every box is ticked. Expected behavior is defined in [requirements.md](requirements.md).

## Automated tests

Run with pytest against the test database.

### Register

- [x] A valid request returns 201 with exactly `id`, `email` and `created_at`
- [x] The stored password is a hash that verifies
- [x] The email is stored in lowercase
- [x] A taken email returns 409, also in different letter case
- [x] An invalid email returns 422

### Password rules

Each refused password reports exactly the rules it breaks.

- [x] 7 characters: `length`
- [x] 129 characters: `length`
- [x] No uppercase letter: `uppercase`
- [x] No lowercase letter: `lowercase`
- [x] No number: `number`
- [x] No special character: `special`
- [x] A space is not a special character: `special`
- [x] An accented letter is not a special character: `special`
- [x] Several broken rules are all reported
- [x] Exactly 8 and exactly 128 characters are accepted
- [x] No 422 response contains the submitted password

### Log in

- [x] Correct details return 200 with a token that works
- [x] The email works in different letter case
- [x] Both demo users can log in with `demo-password`, which breaks the registration rules
- [x] A wrong password and an unknown email return identical 401 responses

### Protected endpoints

`/auth/me` and `/auth/logout` return 401 for a token that is:

- [x] missing or malformed
- [x] expired
- [x] signed with another key
- [x] for a deleted user

### Log out

- [x] The token stops working
- [x] Another token of the same user also stops working
- [x] Another user's token still works
- [x] The user can log in again

### Settings and existing behavior

- [x] A missing or short `SECRET_KEY` stops the app from starting
- [x] All tests from earlier phases still pass

## CI

- [x] The backend job passes on the pull request
- [x] The frontend job passes on the pull request

## Manual checks

- [x] The register form shows the password rules, and marks the ones a weak password breaks
- [x] Registering leads to the login page with the "Account created" message
- [x] A demo user can log in
- [x] The login survives a refresh and opening a new tab
- [x] Logging out returns to the login page, and `/` then redirects to `/login`
- [x] While logged in, `/login` and `/register` redirect to `/`
- [x] Logging out in one browser ends the session in another at its next refresh
- [x] With the backend stopped, `/` shows an error, and retry works once it is running, without logging in again
- [x] `/status` works while logged out
- [x] At 375 px width, every page is usable with no sideways scrolling

## Review

- [x] No `.env` file or real secret is tracked
- [x] `fetch(` appears only in `services/api.js`
- [x] No user content is rendered as raw HTML: `grep -rn dangerouslySetInnerHTML frontend/src` finds nothing
- [x] The password rules are used only by the register request
- [x] Nothing listed as out of scope was added
- [x] The new commands in `README.md` and `CLAUDE.md` have been run and work

## Phase 3 is complete when

- [x] A token stops working after logout
- [x] Protected endpoints return 401 without a valid token
- [x] Logged-out visitors are sent to login
- [x] All tests pass in CI
- [x] Every phase 3 item in the [roadmap](../roadmap.md) is ticked
