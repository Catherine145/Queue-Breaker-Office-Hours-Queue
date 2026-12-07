# Office Hours Queue

A simple Flask web app that turns office hours into a fair, live queue.
An instructor opens a session, students join with a short topic, and everyone sees their
live position and estimated wait (`position × average minutes`).

- **Live link (free on Vercel):** <https://office-hours-queue-vert.vercel.app>
- **GitHub repository:** <https://github.com/Catherine145/Queue-Breaker-Office-Hours-Queue>
- **Jira workspace (project `SCRUM`):** <https://queuebreakers.atlassian.net>
- **New here or studying this project?** Start with [`STUDY_GUIDE.md`](STUDY_GUIDE.md).
- **Deliverables:** [`project_docs/presentation/`](project_docs/presentation/),
  [`project_docs/report/`](project_docs/report/), and
  [`project_docs/demo/`](project_docs/demo/).

---

## What is in the app

**Student**

- Browse open rooms with live counts and wait estimates.
- Join with Student ID, name, optional phone, topic, and category.
- See a live ticket with position and estimated wait.
- Update the topic, leave the queue, or join anonymously.
- Check a Student ID from any device and read the public calendar.
- Browse Past Q&As built from completed visits.

**TA / Instructor**

- Password-protected workspace with individual staff accounts.
- Open and close a room; set course, location, hours, and average service time.
- See the waiting list with topics, phones, tags, and estimated waits.
- Call next, mark done with a tip, mark no-show, or remove a waiting entry.
- Export a session as CSV, publish a calendar, and cancel today with notices.
- Generate email / WhatsApp alert links for bookings and cancellations.

**Coordinator**

- Session history with joined, served, and left counts.
- Searchable Past Q&As with tags and answers.
- A simple record of which topics keep coming back.

---

## Folder map (organized by purpose)

```text
web_app/                               # The Flask web app (routes, models, queue rules, HTML, CSS/JS)
app_tests/                             # Unit & integration tests (pytest)
bdd_scenarios/                         # Gherkin behavior scenarios (behave)
project_docs/
  ├── agile_process/                   # Vision, backlog, sprints, velocity, DoD, user feedback, Jira guide
  ├── technical_and_demo/              # Architecture, deploy guide, demo script, release notes
  ├── screenshots/                     # Current app screenshots
  ├── presentation/                    # PowerPoint deck
  ├── report/                          # Editable Word report
  └── demo/                            # Silent English demo video and captions
course_labs/
  ├── lab_assignment_pdfs/             # Original Lab 4–7 PDF sheets
  ├── lab4_sprint_planning/            # Sprint planning simulation, Jira setup & WIP experiment
  ├── lab5_user_stories/               # Story map, top stories, INVEST & Planning Poker
  ├── lab6_static_analysis/            # Grades kata, Ruff/Pylint & legacy fees refactoring
  └── lab7_tdd_and_bdd/                # Registration TDD kata, BDD & legacy invoice refactoring
scripts/                               # Helper scripts (local temporary public tunnel)
```

---

## Run locally

```powershell
.\.venv\Scripts\Activate.ps1
python seed.py --reset
flask --app web_app.app run
```

Open <http://127.0.0.1:5000/>.

The default local staff passwords are `INST2026` (instructor) and `TA2026` (TA). Set
`INSTRUCTOR_PASSWORD` and `TA_PASSWORD` to override them.

---

## Tests & linter

```powershell
pytest --cov=web_app --cov-report=term-missing
behave
ruff check web_app app_tests bdd_scenarios seed.py wsgi.py
```

| Check | Result |
| --- | --- |
| `pytest` | 83 passed; 87% overall coverage |
| `behave` | 10 scenarios / 48 steps passed |
| `ruff` | clean on app, tests, and scenarios |
| Lab 6 (`course_labs/lab6_static_analysis/`) | 23 passed |
| Lab 7 (`course_labs/lab7_tdd_and_bdd/`) | 11 passed, 100% coverage; 7 behave scenarios |

The queue rules have 95% coverage; models have 98%. The lower coverage in the notification
and Vercel-sync modules is expected because they depend on external credentials or
serverless-only behaviour.

---

## Key rules

- `estimated_wait(position, minutes)` returns `position × minutes` (`0` if `position < 1`).
- `name_key(name)` trims spaces and ignores case, so each student holds at most one active
  place per open queue. The rule also compares the Student ID.
- Only the serving student can be marked done or no-show.
- A closed session cannot accept new students.

---

## Deployment

- **Live demo:** Vercel, free. The serverless demo keeps interactive edits in a signed
  cookie, so it is ideal for a demonstration but not for shared production data.
- **Permanent free path:** Render web service + Neon PostgreSQL. See
  [`project_docs/technical_and_demo/deploy.md`](project_docs/technical_and_demo/deploy.md).
- **Alternative:** PythonAnywhere free tier with persistent SQLite.
- **Local sharing:** `scripts/share.ps1` starts the app and a free Cloudflare quick tunnel.
- **Self-hosting:** `Dockerfile`, `docker-compose.yml`, `gunicorn`, and `/healthz`.

Environment variables: `DATABASE_URL`, `SECRET_KEY`, `INSTRUCTOR_PASSWORD`, `TA_PASSWORD`,
and optional `SMTP_*` / `WHATSAPP_API_*` for automatic delivery. Without those credentials,
the app generates one-click email/WhatsApp links instead of pretending to send.

---

## Delivered artifacts

| Artifact | Path |
| --- | --- |
| Editable Word report | `project_docs/report/Office_Hours_Queue_Report.docx` |
| Presentation | `project_docs/presentation/Office_Hours_Queue_Presentation.pptx` |
| Silent demo video | `project_docs/demo/Office_Hours_Queue_Demo.mp4` |
| Demo caption script | `project_docs/demo/demo-captions.md` |
| Current screenshots | `project_docs/screenshots/` |

The report and presentation contain editable team-name placeholders. Replace them before
submission.
