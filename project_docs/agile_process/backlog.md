# Product backlog — Office Hours Queue

**Backlog owner:** the PO orders the list; the Developers choose how much enters a Sprint.  
**Estimation scale:** Fibonacci story points (0, 1, 2, 3, 5, 8, 13). No story is above 5.

The same 15 stories are in [`jira-import.csv`](jira-import.csv) for Jira import. The story
map and estimation notes are in [`../../course_labs/lab5_user_stories/`](../../course_labs/lab5_user_stories/).

| ID | Story | Points | Priority | Sprint | Status |
| --- | --- | ---: | --- | ---: | --- |
| US01 | Open an office-hours session | 3 | Must | 1 | Done |
| US02 | Close an office-hours session | 2 | Must | 2 | Done |
| US03 | See whether office hours are open | 2 | Must | 1 | Done |
| US04 | Join the queue with a topic | 5 | Must | 1 | Done |
| US05 | Prevent duplicate active entries | 3 | Must | 3 | Done (carried from Sprint 2) |
| US06 | See a live queue position | 3 | Must | 2 | Done |
| US07 | See an estimated waiting time | 5 | Must | 2 | Done |
| US08 | See waiting students and topics as instructor | 3 | Must | 1 | Done |
| US09 | Call the next student | 3 | Must | 2 | Done |
| US10 | Mark the current student done | 3 | Must | 3 | Done |
| US11 | See my queue status | 2 | Must | 3 | Done |
| US12 | View session history | 3 | Must | 3 | Done |
| US13 | Leave the queue before being called | 3 | Should | 4 | Done |
| US14 | Tag common questions for an FAQ | 5 | Could | 4 | Done |
| US15 | Hide names on the public queue | 5 | Could | 4 | Done |

**Total:** 50 points. MVP line: US01–US12 (37 points). Stretch: US13–US15 (13 points).

## US01 — Open an office-hours session

**As an instructor**, I want to open an office-hours session so that students can join the
queue.

- **Points:** 3 · **Priority:** Must · **Sprint:** 1
- **INVEST:** independent of the queue display; small enough for one day; testable through
  the form and the session page.

**Acceptance criteria**

- Given I am on the “Start a session” page, when I enter a course, instructor, optional
  location and an average service time, then the session is created and opened.
- Given I leave the course or instructor empty, when I submit, then the form is shown
  again with an error and no session is created.
- Given I enter an average service time outside 1–60 minutes, when I submit, then the
  form is rejected with a clear message.
- Given the session is created, when I land on the instructor page, then I can copy the
  student link.

## US02 — Close an office-hours session

**As an instructor**, I want to close an office-hours session so that no new students can
join.

- **Points:** 2 · **Priority:** Must · **Sprint:** 2
- **INVEST:** independent; small; testable by trying to join after closing.

**Acceptance criteria**

- Given an open session, when I close it, then its status becomes Closed and the join form
  disappears.
- Given a student is being served when the session closes, then that entry is marked Done.
- Given students are still waiting when the session closes, then their entries are marked
  Left (cancelled) and they are removed from the active queue.
- Given a closed session, when a student tries to join, then the request is rejected with
  a message that the session is closed.

## US03 — See whether office hours are open

**As a student**, I want to see whether office hours are open so that I know whether I can
join.

- **Points:** 2 · **Priority:** Must · **Sprint:** 1
- **INVEST:** independent; small; testable from the home page.

**Acceptance criteria**

- Given the home page, when at least one session is open, then open sessions are listed
  with course, instructor, location and a green Open badge.
- Given the home page, when a session is closed, then it appears in the recent history
  list with a Closed badge.
- Given no session exists, then the page shows an empty state with a link to start one.

## US04 — Join the queue with a topic

**As a student**, I want to join the queue with a short topic so that the instructor knows
what I need help with.

- **Points:** 5 · **Priority:** Must · **Sprint:** 1
- **INVEST:** valuable on its own; testable with a session and a form; small enough to
  finish in one Sprint.

**Acceptance criteria**

- Given an open session and no active entry for me, when I submit my name and a topic,
  then one queue entry is created and my position is shown.
- Given I submit an empty name or an empty topic, when I submit, then the request is
  rejected and no entry is created.
- Given I choose a tag, when I join, then the tag is saved with my entry; without a tag the
  entry is still valid.
- Given I tick “Hide my name”, when I join, then the public list shows “Anonymous” but the
  instructor still sees my name.

## US05 — Prevent duplicate active entries

**As the system**, I want to prevent a student from joining an open queue more than once
so that queue positions remain fair.

- **Points:** 3 · **Priority:** Must · **Sprint:** 3 (carried from Sprint 2)
- **INVEST:** testable with case and whitespace variations; independent of the UI.

**Acceptance criteria**

- Given I already have a Waiting or Serving entry, when I try to join again, then the
  request is rejected and my original entry is unchanged.
- Given my previous entry is Done or Left, when I join again, then a new entry is allowed.
- Given I type my name with different capital letters or extra spaces, when I join again,
  then it is still recognised as the same student.
- Given the request is rejected, then the queue still contains exactly one active entry
  for me.

## US06 — See a live queue position

**As a student**, I want to see my live position in the queue so that I know when my turn
is approaching.

- **Points:** 3 · **Priority:** Must · **Sprint:** 2
- **INVEST:** independent; observable; testable through the JSON endpoint and the page.

**Acceptance criteria**

- Given I am waiting, when the entry ahead of me is marked Done or leaves, then my position
  decreases by one.
- Given I am waiting, when the instructor calls the next student, then the called student
  leaves the waiting list and the remaining positions are recalculated.
- Given the queue changes while my page is open, then the page refreshes within 8 seconds
  without a manual reload.

## US07 — See an estimated waiting time

**As a student**, I want to see an estimated waiting time so that I can plan while
waiting.

- **Points:** 5 · **Priority:** Must · **Sprint:** 2
- **INVEST:** testable with a table of positions and service times; independent of names.

**Acceptance criteria**

- Given I am at position 1 and the average service time is 8 minutes, then my estimate is
  8 minutes.
- Given I am at position 3, then my estimate is 3 × the average service time.
- Given the average service time changes when the session is opened, then every waiting
  estimate uses the new value.
- Given I am being served or my entry is finished, then the estimate is 0 / not shown.

## US08 — See waiting students and topics as instructor

**As an instructor**, I want to see waiting students and their topics so that I can
prepare before calling them.

- **Points:** 3 · **Priority:** Must · **Sprint:** 1
- **INVEST:** independent; small; testable from the instructor page.

**Acceptance criteria**

- Given the session is open, when I open the instructor page, then waiting entries appear
  in queue order with position, name, topic and tag.
- Given an entry is anonymous, then I still see the student’s real name with an
  “anonymous in public” badge.
- Given the queue is empty, then the page says nobody is waiting and shows the share link.

## US09 — Call the next student

**As an instructor**, I want to call the next student so that the queue progresses in
order.

- **Points:** 3 · **Priority:** Must · **Sprint:** 2
- **INVEST:** independent; testable; small.

**Acceptance criteria**

- Given at least one student is waiting and nobody is being served, when I press “Call next
  student”, then the first waiting entry becomes Serving.
- Given someone is already being served, when I press “Call next”, then the action is
  refused and the current student is unchanged.
- Given nobody is waiting, then the button is disabled and the request is refused.

## US10 — Mark the current student done

**As an instructor**, I want to mark the called student as done so that the next student
can be served.

- **Points:** 3 · **Priority:** Must · **Sprint:** 3
- **INVEST:** independent; small; testable with one entry.

**Acceptance criteria**

- Given a student is being served, when I press “Mark done”, then the entry becomes Done
  and its finish time is recorded.
- Given the entry becomes Done, then the remaining waiting positions are recalculated.
- Given nobody is being served, when I press “Mark done”, then the request is refused with
  a message and no entry changes.

## US11 — See my queue status

**As a student**, I want to see whether I am Waiting, Serving, Done or Left so that I
understand my current state.

- **Points:** 2 · **Priority:** Must · **Sprint:** 3
- **INVEST:** independent; small; testable from the student page.

**Acceptance criteria**

- Given I have an entry, when its status changes, then the student page shows the latest
  status label.
- Given I am being served, then the page shows “It is your turn” and the instructor’s name.
- Given my entry is Done, then the page offers the join form again for a new question.
- Given my entry was cancelled, then the page explains that I left and can rejoin while
  the session is open.

## US12 — View session history

**As an instructor**, I want to view completed entries from a session so that I can review
who was served.

- **Points:** 3 · **Priority:** Must · **Sprint:** 3
- **INVEST:** independent; testable with closed sessions only.

**Acceptance criteria**

- Given at least one closed session, when I open History, then I see date, course,
  instructor, number joined, served and left.
- Given I open a closed session, then its final queue shows each student’s status.
- Given a session is still open, then it does not appear in History.
- Given a cancelled entry, then it is counted as Left, not as served.

## US13 — Leave the queue before being called

**As a student**, I want to leave the queue before being called so that I can withdraw if
I no longer need help.

- **Points:** 3 · **Priority:** Should · **Sprint:** 4
- **INVEST:** independent; testable through the session cookie; small.

**Acceptance criteria**

- Given I am Waiting, when I press “Leave queue”, then my entry becomes Left and disappears
  from the waiting list.
- Given I leave, then the positions of the students behind me decrease.
- Given I am Serving or Done, when I try to leave, then the request is refused.
- Given I did not create the entry, when I try to cancel it, then the request is forbidden.

## US14 — Tag common questions for an FAQ

**As an instructor**, I want to tag common question topics so that repeated questions can
be identified.

- **Points:** 5 · **Priority:** Could · **Sprint:** 4
- **INVEST:** valuable for the FAQ; testable by completing tagged entries; independent of
  the queue order.

**Acceptance criteria**

- Given I join, when I choose a tag from the fixed list, then the tag is stored with my
  entry.
- Given tagged entries are Done, when I open the FAQ, then tags are counted and ordered by
  frequency.
- Given an entry has no tag, then it is not counted in the FAQ.
- Given a tag is not in the fixed list, then it is ignored rather than stored.

## US15 — Hide names on the public queue

**As a student**, I want the public queue display to hide other students’ names so that
personal information is not exposed.

- **Points:** 5 · **Priority:** Could · **Sprint:** 4
- **INVEST:** testable with one anonymous entry; independent of the instructor view.

**Acceptance criteria**

- Given I tick “Hide my name”, when the public queue is displayed, then my entry shows
  “Anonymous”.
- Given my entry is anonymous, when the live API returns the queue, then it returns
  “Anonymous” and not my real name.
- Given an instructor opens the instructor page, then the real name is still visible to
  the instructor with a badge.
- Given the public session page is closed, then anonymous entries stay anonymous in the
  final summary.

## INVEST review

Each story was checked by a teammate who did not write it. The main fixes from the review
were:

- US04 originally mixed joining and duplicate prevention; duplicate prevention was split
  into US05.
- US12 originally included tagging; tagging became US14.
- US14 was rewritten to say what the FAQ shows, not how the database stores it.
- US15 originally said “hide all names”; it was changed to opt-in anonymous mode so the
  instructor can still run the session.
