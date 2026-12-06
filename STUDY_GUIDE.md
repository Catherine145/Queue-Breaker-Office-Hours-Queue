# Study Guide — Office Hours Queue

A simple, plain-English guide to everything in this project so you can study it quickly.

---

## 1. What does the app do?

Students usually wait in a hallway during office hours without knowing when it is their turn.
This app turns office hours into a simple live queue:

1. **Instructor** signs in to the protected workspace, opens a room, and enters the course, instructor name, room, hours, and average minutes per student.
2. **Students** open the session link, enter their Student ID + name + short topic (plus optional phone, tag, and "Hide my name"), and see their **queue position** and **estimated wait**.
3. **Instructor** sees everyone's topics, clicks **Call next student**, then **Mark done** (with an optional tip) when finished, and **Close session** at the end.
4. **Closed sessions** move to **History**, and completed tags/answers feed the **Past Q&As** page.
5. The deployed version also has a **public calendar**, **urgent cancellation** with notices, **booking alerts**, **Student ID lookup**, **CSV export**, and **individual staff accounts**.

---

## 2. How the code is structured (`web_app/`)

| File | What it does (in one line) |
| --- | --- |
| `web_app/app.py` | Creates and configures the Flask app, database connection, and error pages. |
| `web_app/extensions.py` | Holds the single `db = SQLAlchemy()` database object. |
| `web_app/models.py` | Defines the database tables: sessions, queue entries, schedule entries, staff accounts, alert settings, booking alerts, and cancellation notices. |
| `web_app/queue_logic.py` | Pure Python rules (no Flask/DB) so they are super easy to unit-test. |
| `web_app/routes.py` | Handles all pages, form submits, auth, CSV, the JSON live-update API (`/api/session/<id>`), and `/healthz`. |
| `web_app/notifications.py` | Builds email/WhatsApp links and cancellation notices; automatic sending is optional. |
| `web_app/vercel_demo_sync.py` | Signed-cookie snapshots for the free Vercel demo. |
| `web_app/templates/` | HTML templates for the home page, student portal, session, instructor hub, calendar, history, FAQ, and auth. |
| `web_app/static/` | `style.css` for design and `live.js` which checks `/api/session/<id>` every few seconds. |

---

## 3. What is new in the deployed version (post-MVP)

The course MVP is the 15-story backlog (US01–US15, 50 points). After the MVP, the deployed
demo added an operations layer so it can survive a real office-hours week:

- Password-protected TA / Instructor workspace and individual staff accounts.
- Public calendar with available days, days off, and urgent off.
- Urgent cancellation with WhatsApp/in-app notices for waiting students.
- Booking alerts by email or WhatsApp (one-click links; automatic sending needs credentials).
- Student ID lookup from any device.
- CSV export, session statistics, and a searchable Past Q&As page.
- Live auto-refresh through a small JSON endpoint.

The MVP rules did not change; these are additions around them.

---

## 4. Two core rules to remember

1. **Estimated wait formula:**
   ```python
   estimated_wait(position, service_minutes) = position * service_minutes
   ```
   - Position 1 with 8 min average = **8 minutes**.
   - Position 0 or negative = **0 minutes**.

2. **No duplicate active place in the same queue:**
   ```python
   name_key(name) = " ".join(name.split()).casefold()
   ```
   - Trims extra spaces and ignores uppercase/lowercase, so `"Student A"` and `"  student   a "` count as the same person.
   - Only `waiting` and `serving` count as active. Once `done` or `cancelled`, the student can join again.

---

## 5. Testing: TDD vs BDD (how they differ here)

| Type | Folder | Tool | What it tests |
| --- | --- | --- | --- |
| **Unit tests** | `app_tests/test_queue_logic.py` | `pytest` | Pure functions (`estimated_wait`, `name_key`, `check_can_join`, `check_can_call`) without starting a server. |
| **Route / Integration tests** | `app_tests/test_app.py` | `pytest` | Full HTTP requests (`GET /`, `POST /join`, `POST /call-next`, JSON API) with a temp database. |
| **BDD scenarios** | `bdd_scenarios/queue.feature` | `behave` | Plain-English `Given / When / Then` user stories mapped to Python steps in `steps/queue_steps.py`. |

Current results: **83 pytest tests passed** (48 app tests + 35 queue-logic tests), **87%
overall coverage** (95% for `queue_logic.py`), **10 BDD scenarios / 48 steps passed**, and
**Ruff clean**.

---

## 6. What each Course Lab covers (`course_labs/`)

- **Lab 4 — Sprint Planning (`lab4_sprint_planning/`)**
  - How a team picks stories based on **capacity** (person-days minus 20% buffer), writes a **Sprint Goal**, breaks stories into tasks (≤ 1 day each), sets **WIP limits** on Jira (`In Progress = 4`, `In Review = 2`), and proves why multitasking hurts using the **WIP experiment** (**Little's Law**: lower WIP = faster delivery).
- **Lab 5 — User Stories & Estimation (`lab5_user_stories/`)**
  - Writing stories (`As a ... I want ... so that ...`), checking **INVEST** quality, drawing a **Story Map** with an **MVP line** (US01–US12 = 37 pts above the line, US13–US15 = 13 pts below), estimating with **Planning Poker** (Fibonacci points), and forecasting Sprints (`37 ÷ 13 ≈ 3 Sprints`).
- **Lab 6 — Pair Programming & Static Analysis (`lab6_static_analysis/`)**
  - Using **Ruff** and **Pylint** to find code smells and complexity before bugs ship (`legacy_fees.py` is the messy "before" version; `fees.py` is the clean refactored version with characterization tests).
- **Lab 7 — TDD, BDD & Refactoring (`lab7_tdd_and_bdd/`)**
  - **Red → Green → Refactor** loop on `registration.py`, writing Gherkin BDD scenarios, and refactoring `legacy_invoice.py` → `invoice.py` using **SOLID** principles (Dependency Inversion with a `Writer` interface so tests use `FakeWriter` instead of writing files, and Open/Closed with a strategy dictionary).

---

## 7. Useful commands to run locally

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Reset demo data
python seed.py --reset

# Run the app locally
flask --app web_app.app run

# Run all tests & linter
pytest
behave
ruff check web_app app_tests bdd_scenarios seed.py wsgi.py
```
