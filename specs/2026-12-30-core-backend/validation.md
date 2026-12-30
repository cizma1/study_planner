# Core Backend: Validation

The pull request can be merged when every box is ticked. Expected behavior is defined in [requirements.md](requirements.md).

## Automated tests

Run with pytest against the test database.

### Every record type

- [ ] Creating returns 201 with exactly the documented fields, and the record is in the database
- [ ] Listing returns the documented order
- [ ] Deleting returns 204, and the record is gone
- [ ] A missing record returns 404
- [ ] An ID that is not a number, or is too large, returns 422
- [ ] Missing required fields, unknown fields and null characters return 422

### Subjects and tags

- [ ] Getting one returns 200, and editing changes only the fields sent
- [ ] Names are trimmed, and a blank name returns 422
- [ ] Names of 100 characters are accepted, and 101 refused; the same for `professor`
- [ ] `null` clears `professor` and `exam_date`, and is refused for `name` and `color`
- [ ] A blank `professor` is saved as `null`
- [ ] A duplicate name returns 409 when creating and when renaming, and changes nothing
- [ ] Two users can use the same name
- [ ] Saving a record with its own unchanged name works
- [ ] A subject with tasks returns 409 on delete, and the subject and its tasks remain
- [ ] A tag gets the default color, and an invalid color returns 422
- [ ] Deleting a tag keeps its tasks

### Tasks

- [ ] A task is returned with its full subject and tags
- [ ] The status is `pending` by default, and an unknown one returns 422
- [ ] The filter returns only matching tasks for each status, and an unknown status returns 422
- [ ] Getting one returns 200, and editing changes only the fields sent
- [ ] `null` clears `due_date` and `notes`, and is refused for `title`, `subject_id`, `status` and `tag_ids`
- [ ] Titles of 200 characters are accepted, and 201 refused; notes of 10,000 are accepted, and 10,001 refused
- [ ] Notes keep their spaces and line breaks
- [ ] Tags can be added, replaced and removed, and a repeated ID counts once
- [ ] `updated_at` changes when only the tags change
- [ ] A subject or tag that does not exist returns 404, and nothing is saved
- [ ] A subject or tag deleted at the same moment returns 404, not 500
- [ ] Deleting a task deletes its study sessions but not its subject or tags
- [ ] Listing many tasks uses as many queries as listing a few

### Study sessions

- [ ] 1 and 1,440 minutes are accepted; 0 and 1,441 return 422
- [ ] Today and one day ahead are accepted; two days ahead returns 422

### Ownership and login

- [ ] Every endpoint returns 401 without a token
- [ ] Every endpoint that takes an ID returns the same 404 for another user's record as for a missing one, and leaves that record unchanged
- [ ] Lists contain only the user's own records
- [ ] A task cannot use another user's subject or tag, when creating or editing
- [ ] No response contains `user_id`
- [ ] These tests fail if an endpoint is missing from them

### Existing behavior

- [ ] All tests from earlier phases still pass
- [ ] `alembic check` finds no schema change

## CI

- [ ] The backend job passes on the pull request
- [ ] The frontend job passes on the pull request

## Manual checks

Run the backend with the seeded data, and open `http://localhost:8000/docs`.

- [ ] Log in as Ana, paste the token under **Authorize**, and list her tasks with their subjects and tags
- [ ] Create, edit and delete a subject, a tag and a task
- [ ] Log a study session on a task, list it and delete it
- [ ] Filter tasks by status
- [ ] Deleting a subject that has tasks returns 409
- [ ] Log in as Ben and open one of Ana's tasks by its ID: 404

## Review

- [ ] No `.env` file or real secret is tracked
- [ ] Every query in the new routers is filtered by the current user
- [ ] Nothing listed as out of scope was added
- [ ] The new steps in `README.md` and `CLAUDE.md` have been run and work

## Phase 4 is complete when

- [ ] All endpoints are validated and tested
- [ ] No user can reach another user's data
- [ ] All tests pass in CI
- [ ] Every phase 4 item in the [roadmap](../roadmap.md) is ticked
