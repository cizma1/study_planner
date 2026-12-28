# Authentication: Validation

The pull request can be merged when every box is ticked. Expected behavior is defined in [requirements.md](requirements.md).

## Automated tests

Run with pytest against the test database.

### Register

- [ ] A valid request returns 201 with exactly `id`, `email` and `created_at`
- [ ] The stored password is a hash that verifies
- [ ] The email is stored in lowercase
- [ ] A taken email returns 409, also in different letter case
- [ ] An invalid email returns 422

### Password rules

Each refused password reports exactly the rules it breaks.

- [ ] 7 characters: `length`
- [ ] 129 characters: `length`
- [ ] No uppercase letter: `uppercase`
- [ ] No lowercase letter: `lowercase`
- [ ] No number: `number`
- [ ] No special character: `special`
- [ ] A space is not a special character: `special`
- [ ] An accented letter is not a special character: `special`
- [ ] Several broken rules are all reported
- [ ] Exactly 8 and exactly 128 characters are accepted
- [ ] No 422 response contains the submitted password

### Log in

- [ ] Correct details return 200 with a token that works
- [ ] The email works in different letter case
- [ ] Both demo users can log in with `demo-password`, which breaks the registration rules
- [ ] A wrong password and an unknown email return identical 401 responses

### Protected endpoints

`/auth/me` and `/auth/logout` return 401 for a token that is:

- [ ] missing or malformed
- [ ] expired
- [ ] signed with another key
- [ ] for a deleted user

### Log out

- [ ] The token stops working
- [ ] Another token of the same user also stops working
- [ ] Another user's token still works
- [ ] The user can log in again

### Settings and existing behavior

- [ ] A missing or short `SECRET_KEY` stops the app from starting
- [ ] All tests from earlier phases still pass

## CI

- [ ] The backend job passes on the pull request
- [ ] The frontend job passes on the pull request

## Manual checks

- [ ] The register form shows the password rules, and marks the ones a weak password breaks
- [ ] Registering leads to the login page with the "Account created" message
- [ ] A demo user can log in
- [ ] The login survives a refresh and opening a new tab
- [ ] Logging out returns to the login page, and `/` then redirects to `/login`
- [ ] While logged in, `/login` and `/register` redirect to `/`
- [ ] Logging out in one browser ends the session in another at its next refresh
- [ ] With the backend stopped, `/` shows an error, and retry works once it is running, without logging in again
- [ ] `/status` works while logged out
- [ ] At 375 px width, every page is usable with no sideways scrolling

## Review

- [ ] No `.env` file or real secret is tracked
- [ ] `fetch(` appears only in `services/api.js`
- [ ] No user content is rendered as raw HTML: `grep -rn dangerouslySetInnerHTML frontend/src` finds nothing
- [ ] The password rules are used only by the register request
- [ ] Nothing listed as out of scope was added
- [ ] The new commands in `README.md` and `CLAUDE.md` have been run and work

## Phase 3 is complete when

- [ ] A token stops working after logout
- [ ] Protected endpoints return 401 without a valid token
- [ ] Logged-out visitors are sent to login
- [ ] All tests pass in CI
- [ ] Every phase 3 item in the [roadmap](../roadmap.md) is ticked
