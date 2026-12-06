# Product vision — Office Hours Queue

**Team:** Queue Breakers (Group 1)  
**Course:** SET 312 — Agile Software Engineering  

## The problem

Office hours are announced as a time window, not as a queue. Students arrive at the
start, fill the corridor, and then sit for an hour without knowing whether they are next
or fifth. Instructors cannot see who is waiting or what they need, so they cannot group
similar questions or prepare while a student walks in. Students who leave to study
somewhere comfortable risk losing their place.

## Who has the problem

| User | What they need |
| --- | --- |
| Student | A fair place in line, a realistic wait estimate, and a way to leave without disrupting the queue |
| Instructor / TA | A live view of who is waiting, their topics, and one clear action: call next or mark done |
| Course coordinator (indirect) | A record of which topics were handled in office hours |

## Our vision

> A student can join an office-hours queue from a phone, see an honest wait estimate, and
> come back exactly when it is their turn — while the instructor sees the topics and keeps
> the session moving in order.

## MVP

1. An instructor opens an office-hours session with course, instructor, location and an
   average service time, and can close it.
2. A student joins with a name and a short topic, optionally with a tag and anonymous
   mode, and sees a live position and estimated wait.
3. The instructor sees the waiting list with topics, calls the next student, and marks the
   current student done.
4. Closed sessions are kept in a history page; a small FAQ shows the most common tags.

**Key business rule:** a student holds at most one active place in an open queue, and
estimated wait = queue position × average service time.

The course MVP is the 15-story backlog (US01–US15, 50 points). The deployed demo also has
an operations layer added after the course MVP: a protected staff workspace, individual
staff accounts, a public calendar, urgent cancellation, booking/cancellation alert links,
Student ID lookup, and CSV export. Those extensions are described in the report and in
`technical_and_demo/release-notes.md`; they do not change the original MVP acceptance.

## What is deliberately not in the MVP

- Student or instructor accounts. The course MVP uses links; the deployed version adds a
  protected staff workspace as a post-MVP extension.
- Automatic notifications by e-mail, SMS or push. The deployed version generates one-click
  email/WhatsApp links; automatic sending needs external credentials.
- Multiple TAs serving the same queue at the same time.
- Real student records or real personal data.

## Success measures

| Measure | Target |
| --- | --- |
| A new student can join from the shared link in under 30 seconds | 3 of 3 test users |
| The displayed position is correct after a call-next or a cancellation | 100% of BDD scenarios |
| The instructor can run a complete session without refreshing the page | Yes |
| Unit tests for the queue rules | ≥ 90% line coverage |
| Test users who requested a follow-up feature | 3 of 3 (US13–US15) |

## Elevator pitch

Office hours should not be a corridor. Queue Breakers gives every student a numbered place
and an honest wait estimate, and gives the instructor a live list of topics so the next
student is always ready.
