# Core Backend: Validation

The pull request can be merged when every box is ticked. Expected behavior is defined in [requirements.md](requirements.md).

## Automated tests

Run with pytest against the test database.

### Every record type

- [x] Creating returns 201 with exactly the documented fields, and the record is in the database
- [x] Listing returns the documented order
- [x] Deleting returns 204, and the record is gone
- [x] A missing record returns 404
- [x] An ID that is not a number, or is too large, returns 422
- [x] Missing required fields, unknown fields and null characters return 422

### Subjects and tags

- [x] Getting one returns 200, and editing changes only the fields sent
- [x] Names are trimmed, and a blank name returns 422
- [x] Names of 100 characters are accepted, and 101 refused; the same for `professor`
- [x] `null` clears `professor` and `exam_date`, and is refused for `name` and `color`
- [x] A blank `professor` is saved as `null`
- [x] A duplicate name returns 409 when creating and when renaming, and changes nothing
- [x] Two users can use the same name
- [x] Saving a record with its own unchanged name works
- [x] A subject with tasks returns 409 on delete, and the subject and its tasks remain
- [x] A tag gets the default color, and an invalid color returns 422
- [x] Deleting a tag keeps its tasks

### Tasks

- [x] A task is returned with its full subject and tags
- [x] The status is `pending` by default, and an unknown one returns 422
- [x] The filter returns only matching tasks for each status, and an unknown status returns 422
- [x] Getting one returns 200, and editing changes only the fields sent
- [x] `null` clears `due_date` and `notes`, and is refused for `title`, `subject_id`, `status` and `tag_ids`
- [x] Titles of 200 characters are accepted, and 201 refused; notes of 10,000 are accepted, and 10,001 refused
- [x] Notes keep their spaces and line breaks
- [x] Tags can be added, replaced and removed, and a repeated ID counts once
- [x] `updated_at` changes when only the tags change
- [x] A subject or tag that does not exist returns 404, and nothing is saved
- [x] A subject or tag deleted at the same moment returns 404, not 500
- [x] A task deleted right after it is saved does not cause a 500
- [x] Deleting a task deletes its study sessions but not its subject or tags
- [x] Listing many tasks uses as many queries as listing a few

### Study sessions

- [x] 1 and 1,440 minutes are accepted; 0 and 1,441 return 422
- [x] Today and one day ahead are accepted; two days ahead returns 422

### Ownership and login

- [x] Every endpoint returns 401 without a token
- [x] Every endpoint that takes an ID returns the same 404 for another user's record as for a missing one, and leaves that record unchanged
- [x] Lists contain only the user's own records
- [x] A task cannot use another user's subject or tag, when creating or editing
- [x] No response contains `user_id`
- [x] These tests fail if an endpoint is missing from them

### Existing behavior

- [x] All tests from earlier phases still pass
- [x] `alembic check` finds no schema change

## CI

- [x] The backend job passes on the pull request
- [x] The frontend job passes on the pull request

## Manual checks

Run the backend with the seeded data, and open `http://localhost:8000/docs`.

The user ran the first two checks by hand. Claude ran the others, and the user did not repeat them: an automated script went through the same steps on the docs page in Chrome, against a temporary database with the seeded data.

Run by the user:

- [x] Log in as Ana, paste the token under **Authorize**, and list her tasks with their subjects and tags
- [x] Create and edit a subject, a tag and a task

Run by Claude in Chrome, not by the user:

- [x] Delete a subject, a tag and a task
- [x] Log a study session on a task, list it and delete it
- [x] Filter tasks by status
- [x] Deleting a subject that has tasks returns 409
- [x] Log in as Ben and open one of Ana's tasks by its ID: 404

## Review

- [x] No `.env` file or real secret is tracked
- [x] Every query in the new routers is filtered by the current user
- [x] Nothing listed as out of scope was added
- [x] The new steps in `README.md` and `CLAUDE.md` have been run and work

## Phase 4 is complete when

- [x] All endpoints are validated and tested
- [x] No user can reach another user's data
- [x] All tests pass in CI
- [x] Every phase 4 item in the [roadmap](../roadmap.md) is ticked
