# Authentication: Requirements

## Context

This feature is [phase 3 of the roadmap](../roadmap.md). The `users` table, its `token_version` column and Argon2 password hashing exist since phase 2, but nobody can log in yet. This phase adds accounts, so that phase 4 can tie every subject, task and tag to the logged-in user.

It follows the [mission](../mission.md) and [tech stack](../tech-stack.md).

## In scope

- Endpoints to register, log in, log out and get the current user
- A reusable "current user" dependency for every later endpoint
- Register and login pages, a protected home page and a log out button
- The system status page moved to a public address
- Tests, README and `CLAUDE.md` updates

## Out of scope

- Password reset, changing an email or password, and email verification
- Social login and roles
- Renewing a login automatically
- Limiting login attempts; the roadmap requires a decision on this before going live in phase 9
- Subject, task and tag endpoints (phase 4)

No migration is needed.

## Endpoints

| Endpoint | Request body | Success | Errors |
|---|---|---|---|
| `POST /api/auth/register` | `email`, `password` | 201 with `id`, `email`, `created_at` | 409 if the email is taken, 422 |
| `POST /api/auth/login` | `email`, `password` | 200 with `access_token`, `token_type` | 401, 422 |
| `POST /api/auth/logout` | None | 204 | 401 |
| `GET /api/auth/me` | None | 200 with `id`, `email`, `created_at` | 401 |

- Emails are validated and stored in lowercase. Login ignores letter case.
- Registering only creates the account. It does not return a token.
- A wrong password and an unknown email give the same 401 response. They also take about the same time, because a hash is checked either way.
- Registering does reveal that an email is taken. This is accepted, because the user needs to know.
- No response or log contains a password, a hash or `token_version`.

## Password rules

| Code | Rule |
|---|---|
| `length` | 8 to 128 characters |
| `uppercase` | At least one uppercase letter |
| `lowercase` | At least one lowercase letter |
| `number` | At least one number |
| `special` | At least one special character: anything that is not a letter, number or space |

- **Where they apply:** the backend enforces them on `/auth/register` only.
- **Login never applies them.** It only requires a password to be sent. The demo users' `demo-password` breaks the `uppercase` and `number` rules and must keep working.
- Letters with accents, such as `č` and `Š`, are letters, not special characters.
- Spaces are allowed but do not count as special. The password is never trimmed or changed.
- A refused password reports every rule it breaks, not only the first.

### Error format

A refused password gets a 422 in FastAPI's usual format, with the failed rules in `ctx`:

```json
{
  "detail": [
    {
      "type": "password_rules",
      "loc": ["body", "password"],
      "msg": "Password does not meet the rules",
      "ctx": {
        "failed": [
          { "code": "uppercase", "message": "At least one uppercase letter" },
          { "code": "number", "message": "At least one number" }
        ]
      }
    }
  ]
}
```

FastAPI's 422 responses normally repeat what was sent, which here includes the password. An error handler removes the `input` field from every 422 response.

## Token

- Signed with HS256, using `PyJWT` and `SECRET_KEY`.
- Holds the user ID, the user's `token_version`, and the issue and expiry times. It expires after 24 hours.
- Sent as `Authorization: Bearer <token>`.
- Logging out increases `token_version` in a single database update, which ends the user's sessions on every device.

A request gets a 401 when its token is:

- missing or malformed
- expired
- signed with another key
- from before a logout
- for a user who no longer exists

## Configuration

| File | Variable | Rule |
|---|---|---|
| `backend/.env` | `SECRET_KEY` | Required, at least 32 characters |

The app refuses to start without a valid key. The placeholder in `.env.example` is too short on purpose, so it cannot be used by accident. The README gives a command that generates a key.

## Pages

| Path | Who can see it | Content |
|---|---|---|
| `/login` | Logged-out visitors | Login form and a link to register |
| `/register` | Logged-out visitors | Register form with the password rules, and a link to login |
| `/` | Logged-in users | The user's email and a log out button |
| `/status` | Everyone | The existing system status |

### Moving between pages

- A logged-out visitor to `/` goes to `/login`. A logged-in user on `/login` or `/register` goes to `/`.
- After registering, the user goes to `/login`, which shows "Account created. Log in to continue."
- Unknown addresses go to `/`.

### Staying logged in

- The token is kept in localStorage, so a login survives a refresh, new tabs and closing the browser.
- When the app opens with a stored token, it calls `/auth/me` before showing a protected page, with a loading state.
- If that call gets a 401, the token is cleared and the user goes to login.
- If the backend cannot be reached, the token is kept, and the page shows an error with a retry button.
- Any later 401 also clears the token and returns to login.

### Logging out

Logging out always clears the token in this browser. If the backend could not be reached, the login page says that other devices may still be logged in.

### Forms

- The register form always lists the five password rules. After a refused attempt, it marks each failed rule in words as well as color, using the codes from the backend.
- The password rules are checked only in the backend, so the form and the API cannot drift apart.
- Other errors appear next to their field, or above the button when they concern the whole form.
- The button is disabled while a request is in progress.
- Fields have labels and the right `autocomplete` values, so password managers work.

## Decisions

| Decision | Reason |
|---|---|
| Token in localStorage | Staying logged in matters for daily use. A malicious script on the page could read it, so never render user content as raw HTML |
| 24 hours, no automatic renewal | About one login a day, without the extra code of renewal tokens |
| Go to the login page after registering | Chosen by the user; the register endpoint stays simple |
| Public `/status` page | Helps to find the problem when login itself is broken |
| React Router | The app now has several pages |
| Report every failed password rule at once | The user can fix the password in one attempt |
