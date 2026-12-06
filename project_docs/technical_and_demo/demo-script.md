# Demo guide

There are two demo formats:

- **Silent video** — `project_docs/demo/Office_Hours_Queue_Demo.mp4`, about 1:43, English
  on-screen captions, no voiceover. Use this when the presentation needs a reliable demo.
- **Live walkthrough** — about 10 minutes, using the local app or the live Vercel link.
  Use this when the audience wants to ask questions while the app runs.

The app is the main slide. The deck supports it; it does not replace it.

## Before the demo

```powershell
.\.venv\Scripts\Activate.ps1
python seed.py --reset
flask --app web_app.app run
```

Open these tabs:

1. Home page: `http://127.0.0.1:5000/`
2. Student Portal: `http://127.0.0.1:5000/student`
3. Instructor login: `http://127.0.0.1:5000/instructor-login`
4. The seeded session (the seed prints its URL)
5. `project_docs/demo/Office_Hours_Queue_Demo.mp4` as a fallback

Default local staff passwords: `INST2026` (instructor) and `TA2026` (TA).

Keep [`../agile_process/velocity.md`](../agile_process/velocity.md),
[`../agile_process/feedback.md`](../agile_process/feedback.md), and the CI workflow open as
backup evidence.

## Silent video (1:43)

The video follows one clean journey:

1. A student finds an open room.
2. An instructor signs in and opens a new room.
3. The student joins with an ID, topic, and category.
4. The instructor calls the next student.
5. The student sees “It is your turn.”
6. The instructor marks the visit done and saves an answer.
7. The answer appears in Past Q&As; the closed room appears in history.
8. The calendar and the live app link close the demo.

The full caption script is in [`../demo/demo-captions.md`](../demo/demo-captions.md).

## 10-minute live walkthrough

| Time | Section | What happens |
| --- | --- | --- |
| 0:00–1:00 | Problem and vision | The corridor problem, the three users, the MVP scope, and the key rule. |
| 1:00–3:30 | Student journey | Pick a room, join, live ticket, duplicate refusal, leave, anonymous. |
| 3:30–6:00 | Instructor journey | Sign in, dashboard, open a room, call next, done with a tip, no-show, close. |
| 6:00–7:30 | Operations layer | Calendar, urgent off, booking/cancellation alerts, CSV, staff accounts. |
| 7:30–8:30 | Engineering | Tests, coverage, Gherkin, CI, Docker, `/healthz`. |
| 8:30–9:30 | Process | Jira, velocity, the Sprint 2 rejection, feedback stories. |
| 9:30–10:00 | Retrospective and close | The biggest lesson, the live link, and questions. |

### 0:00–1:00 — Problem and vision

> “Office hours are a time window, not a queue. Students wait in a corridor without knowing
> whether they are next, and the instructor cannot see the topics before the student walks
> in. Our app gives each student a numbered place and an honest wait, and gives the
> instructor a live list of topics.”

Say the key rule out loud: **one active place per student, wait = position × average
service time.**

### 1:00–3:30 — Student journey

1. On the home page, point out the open room and the Student Portal.
2. Join as `Student A` with topic `Lab 4 timing`, tag `Debugging`.
3. Show position 1 and the estimate. Say: “8 minutes per student, so position 1 is 8
   minutes.”
4. Open a second window and join as `Student B` with `Pointer arithmetic`. Show position 2
   and 16 minutes.
5. Try to join again as `student a` (lower case, trailing space). Show the refused message.
   Say: “The rule normalises the name and also checks the Student ID.”
6. Join a third student as `Student C` with “Hide my name” ticked. Show `Anonymous` on the
   public list and the real name on the instructor page.
7. As Student A, press **Leave queue**. Show Student B move to position 1.

Keep this section moving; do not explain every button.

### 3:30–6:00 — Instructor journey

1. Sign in to the staff workspace. Point out the dashboard cards and tabs.
2. Show the waiting list with topics, phones, tags, and estimated waits.
3. Press **Call next student**. The first waiting student becomes “Now serving”.
4. Try **Call next** again. Show the message: finish the current student first.
5. Press **Mark done**, add a short tip, and show the entry in Past Q&As.
6. Press **Call next** and **No-show** to show the other outcome.
7. Press **Close session**. Waiting students become Left and cannot rejoin.
8. Open **History** and show the closed session counts. Open **FAQ** and show the most
   common tags.

If the live queue gets stuck, use the seeded session as the backup.

### 6:00–7:30 — Operations layer

1. Open the **Calendar & Days Off** tab. Show a month grid, availability, and a day off.
2. Show **Cancel today**. Explain that waiting students get a cancellation notice, with a
   WhatsApp link when a phone number exists and an in-app notice otherwise.
3. Show **Booking alerts**. Explain the difference between a one-click link and automatic
   sending when SMTP/WhatsApp credentials are configured.
4. Show **Export CSV** on a session.
5. Show **Staff accounts**. Explain that each TA can have a name, role, email, and phone.

### 7:30–8:30 — Engineering

Show the terminal, not a slide:

```text
python -m pytest --cov=web_app --cov-report=term-missing
83 passed
coverage: 87% overall; 95% for queue_logic.py

python -m behave
10 scenarios passed, 48 steps passed

ruff check web_app app_tests bdd_scenarios seed.py wsgi.py
All checks passed!
```

Then open the GitHub Actions run and the `Dockerfile` / `docker-compose.yml`. Say: “The
same commands run on every pull request; CI also builds the Docker image and checks
`/healthz`.”

Mention the TDD evidence: `app_tests/test_queue_logic.py` covers the estimate and duplicate
rules, and `bdd_scenarios/queue.feature` is the BDD version of the same behaviour.

### 8:30–9:30 — Process

1. Open the Jira board. Point out the Sprint goal, the five Sprints, and the rotated PO/SM.
2. Show [`../agile_process/velocity.md`](../agile_process/velocity.md): 13, 13, 11, 13
   accepted points; average 12.5.
3. Show the Sprint 2 rejection: US05 was not accepted because `Student A` and `student a `
   both joined. Say what changed: one normalisation function, one regression test, and a
   refused case in the next review.
4. Show [`../agile_process/feedback.md`](../agile_process/feedback.md): three users, four
   requests, three stories (US13–US15), and one deferred item (automatic notifications).
5. Point out the final numbers: 50/50 story points, 83 tests, 87% coverage, 10 Gherkin
   scenarios.

### 9:30–10:00 — Retrospective and close

> “Our biggest lesson was that a happy-path demo is not acceptance. The PO rejected a story
> we thought was finished, and that rejection made the duplicate rule correct. In the next
> project we will book user feedback earlier and demonstrate a refused case from Sprint 1,
> not Sprint 3.”

Close with the live link and the release tag.

## Q&A preparation

| Likely question | Short answer |
| --- | --- |
| Why is the live Vercel demo not shared? | Serverless disk is temporary, so the demo uses a signed cookie. Render + Neon PostgreSQL is the persistent path. |
| Why add staff login if the MVP did not need it? | The course MVP used links; the deployed version adds a protected workspace and individual staff accounts so real TAs can use it safely. |
| What if two students have the same name? | The rule normalises the full name and also checks the Student ID. Two people with the same full name and ID would still collide; SSO would fix that. |
| Why SQLite? | One classroom, low write volume, zero setup. `DATABASE_URL` allows PostgreSQL in production. |
| Why polling? | A few seconds is enough for a queue and much simpler than WebSockets. The page reloads only when the queue signature changes. |
| Are notifications automatic? | The app generates one-click email/WhatsApp links. Automatic sending needs SMTP or WhatsApp API credentials, which are optional environment variables. |
| What did you cut? | Real student records, SSO, native mobile, multi-TA rooms, predictive waits, and automatic push. They are listed as limitations, not hidden. |
| What would you do with two more weeks? | Move the demo to PostgreSQL, add SSO, run a department pilot, and turn on automatic alerts. |
