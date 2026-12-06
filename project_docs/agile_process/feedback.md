# User feedback

**Method:** three 10-minute sessions during Sprint 3. Each user got the student link on their
own phone and one task: *join the SET 312 queue with a question about the project*. The
interface was not explained first. After the task we asked four questions:

1. What did you expect to happen?
2. What surprised you?
3. What would stop you from using this in a real office hour?
4. What is the one thing you would change?

The users are students outside the project team. No names, student IDs or contact details
are recorded.

## User 1 — second-year student

**Task:** joined with the topic “Git merge conflict”.

> “I like that I can see the wait. I would leave this page open and study, but if I change
> my mind I have no way to leave the queue.”

**Observed:** looked for a “leave” button after joining and could not find one.

**Decision:** add US13 (leave the queue before being called) to Sprint 4. Check that the
position of the next student decreases after a leave.

## User 2 — third-year student

**Task:** joined with the topic “Timing diagram for Lab 4”.

> “I would use this, but I do not want my name on a screen in the corridor. Can I join
> without showing my name to everyone?”

**Observed:** covered the name on the phone while showing the queue to a friend.

**Decision:** add US15 (anonymous mode) to Sprint 4. The instructor must still see the real
name, otherwise the session cannot be run.

## User 3 — fourth-year student

**Task:** joined with the topic “Project idea feedback”.

> “Before I join, I want to know if my question is already answered. Most people ask the
> same three things about the project.”

**Observed:** asked whether the queue had a search or an FAQ.

**Decision:** add US14 (tag common questions and build an FAQ) to Sprint 4. The tag list is
fixed so the data stays usable.

## What changed

| Feedback | Change | Story | Status |
| --- | --- | --- | --- |
| “I need a way to leave the queue” | Leave button for a waiting entry; positions update | US13 | Done |
| “I do not want my name public” | Anonymous checkbox; public page and API show “Anonymous” | US15 | Done |
| “Show me common questions” | Tag list and FAQ counts from done entries | US14 | Done |
| “Tell me when it is my turn” | E-mail/SMS notification | — | Deferred |

**Deferred:** notifications need an external service and a phone number, which the brief
forbids for test data. The team kept the in-page “It is your turn” message instead.

## Small changes without a new story

- The join button says “Join queue” instead of “Submit”.
- The student page shows the estimate next to the position.
- The instructor page explains why “Call next” is disabled.
- A copy-link button was added after a user tried to select the URL by hand.
