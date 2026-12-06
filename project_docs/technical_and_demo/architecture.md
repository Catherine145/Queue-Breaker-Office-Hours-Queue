# Architecture

## Summary

The app is a small server-rendered Flask application. The browser gets HTML from Jinja
templates; JavaScript only polls a JSON endpoint and reloads the page when the queue
changes. SQLAlchemy stores sessions, queue entries, schedule entries, staff accounts, and
alert records. SQLite is the default; PostgreSQL is supported through `DATABASE_URL`.
The queue rules live in a module that does not import Flask or the database, so they can
be tested without a request.

## Components

```text
Browser
  │  HTML form / link
  ▼
Flask routes (web_app/routes.py)
  │  validate, call rules, read/write models
  ├──────────────► queue_logic.py       (pure rules + domain errors)
  ├──────────────► notifications.py     (email / WhatsApp links)
  │
  └──────────────► models.py ──► SQLAlchemy ──► SQLite / PostgreSQL
                         │
                         └──► Jinja templates
live.js ── GET /api/session/<id> ──► routes.api_session ──► JSON
```

| File | Responsibility |
| --- | --- |
| `web_app/app.py` | Application factory, configuration, error pages, demo seeding |
| `web_app/extensions.py` | One `db = SQLAlchemy()` instance |
| `web_app/models.py` | Sessions, queue entries, schedule entries, staff accounts, alerts, notifications |
| `web_app/queue_logic.py` | Status constants, validation, duplicate and call rules, estimate, tags, phone normalisation |
| `web_app/routes.py` | Pages, form actions, auth, CSV, JSON endpoint, health check |
| `web_app/notifications.py` | Email/WhatsApp links, delivery capability, cancellation notices |
| `web_app/vercel_demo_sync.py` | Signed-cookie snapshots for the serverless demo |
| `web_app/templates/` | Student, instructor, calendar, history, FAQ, and auth pages |
| `web_app/static/live.js` | Polling, reload only when the queue signature changes |
| `seed.py` | Demo data for the review and the live demo |
| `wsgi.py` | Production entry point (`gunicorn wsgi:app`) |

## Data model

```mermaid
erDiagram
    OFFICE_HOURS_SESSION ||--o{ QUEUE_ENTRY : has
    OFFICE_HOURS_SESSION ||--o| SESSION_ALERT_SETTING : configures
    OFFICE_HOURS_SESSION ||--o{ BOOKING_ALERT : creates
    OFFICE_HOURS_SESSION ||--o{ CANCELLATION_NOTIFICATION : creates
    QUEUE_ENTRY ||--o{ BOOKING_ALERT : triggers
    QUEUE_ENTRY ||--o{ CANCELLATION_NOTIFICATION : receives

    OFFICE_HOURS_SESSION {
        int id PK
        string course
        string instructor
        string location
        date session_date
        string start_time
        string end_time
        int avg_minutes
        string passcode
        bool is_open
        datetime created_at
        datetime closed_at
    }
    QUEUE_ENTRY {
        int id PK
        int session_id FK
        string student_id
        string name
        string phone
        string topic
        string tag
        string answer
        bool anonymous
        string status
        datetime joined_at
        datetime called_at
        datetime finished_at
    }
    SCHEDULE_ENTRY {
        int id PK
        string instructor
        string course
        date day
        string status
        string start_time
        string end_time
        string note
    }
    STAFF_ACCOUNT {
        int id PK
        string name
        string role
        string password_hash
        string email
        string phone
    }
    SESSION_ALERT_SETTING {
        int id PK
        int session_id FK
        string channel
        string destination
    }
    BOOKING_ALERT {
        int id PK
        int session_id FK
        int entry_id FK
        string channel
        string destination
        string delivery_status
        string message
    }
    CANCELLATION_NOTIFICATION {
        int id PK
        int session_id FK
        int entry_id FK
        string channel
        string delivery_status
        string message
    }
```

Entry statuses: `waiting`, `serving`, `done`, `cancelled`, `no_show`. Only `waiting` and
`serving` count as active for the duplicate rule.

## The key rules

```python
estimated_wait(position, service_minutes) = position * service_minutes
```

The function returns 0 for a position below 1. The same function is used by the student
page, the instructor page, and the JSON endpoint, so the views cannot drift.

The duplicate rule normalises the name before comparing and also checks the Student ID:

```python
name_key(name) = " ".join(name.split()).casefold()
```

`check_can_join` and `check_can_call` raise typed `QueueError` subclasses. The routes catch
those and show a flash message; the pure functions remain independent of HTTP.

## Request flows

### Join

1. `POST /session/<id>/join` reads Student ID, name, phone, topic, tag, and anonymous.
2. `check_can_join` rejects a closed session, empty fields, an invalid phone, or an active
   duplicate.
3. A `QueueEntry` is added; the entry id is stored in the signed session cookie.
4. A booking alert is created if the room has an email/WhatsApp alert destination.
5. The student is redirected to the session page and sees the position and wait estimate.

### Call next / mark done / no-show

1. The instructor page posts to `/call-next`, `/done`, or `/no-show`.
2. `check_can_call` refuses a closed session, an existing serving entry, or an empty queue.
3. The first waiting entry becomes `serving`; mark-done changes `serving` to `done` and
   records `finished_at`; no-show records `no_show`.
4. The page reloads and the positions are recalculated from the waiting list.

### Live update

`live.js` requests `/api/session/<id>` every few seconds. The response contains the serving
entry and the waiting entries with position and wait. If the queue signature (ids of
waiting entries + serving id) changed, the page reloads; otherwise only the "updated at"
text changes. The endpoint sets `Cache-Control: no-store`.

### Staff authentication

- `/instructor-login` accepts a shared instructor/TA password or an individual staff
  account name + password hash.
- A successful login stores `instructor_authed`, `staff_role`, `staff_name`, contact
  details, and an auth version in the signed session.
- Staff routes redirect to the login page when the session is not authenticated.
- A room PIN adds an optional extra unlock for a specific session.

### Schedule and cancellation

- `ScheduleEntry` records available days, planned days off, and urgent off.
- `cancel_sessions_for_instructor` closes the selected rooms and creates
  `CancellationNotification` rows for waiting students.
- Students with a phone get a WhatsApp link; students without a phone see an in-app notice.
- The public calendar reads the same records, so students and staff see one source of truth.

## Configuration and deployment

| Setting | Default |
| --- | --- |
| `SECRET_KEY` | `dev-only-secret` (override in production) |
| `DATABASE_URL` | `sqlite:///office_hours.db` |
| `INSTRUCTOR_PASSWORD` | `INST2026` (override in production) |
| `TA_PASSWORD` | `TA2026` (override in production) |
| `SQLALCHEMY_TRACK_MODIFICATIONS` | `False` |
| `SMTP_*` | optional automatic email delivery |
| `WHATSAPP_API_*` | optional automatic WhatsApp delivery |

`create_app(test_config)` accepts an override dictionary; the tests use a temporary SQLite
file and dispose the engine before deleting it. The Docker image runs `gunicorn` on port
8000 and is started with `docker compose up`.

The Vercel demo uses a signed cookie to carry session snapshots because the serverless
filesystem is temporary. This is a demo mechanism; a real deployment uses PostgreSQL.

## Security and privacy

- Staff routes require an authenticated session; individual accounts use password hashes.
- A room PIN is optional and adds a second lock for sensitive sessions.
- Student phone numbers and IDs are shown only to staff, not on the public queue.
- Anonymous mode hides the name from the public page and JSON API while staff still see it.
- The demo uses generic seed labels, not real student records.
- Secrets and database URLs are read from environment variables, not committed files.

## Testing strategy

| Layer | Tool | What it covers |
| --- | --- | --- |
| Pure rules | pytest | Estimate, name normalisation, join/call checks, tags, phone validation |
| Routes | pytest + Flask test client | Forms, redirects, statuses, JSON, history, auth, schedule, CSV |
| Behaviour | behave | 10 scenarios / 48 steps from the student and instructor journeys |
| Static analysis | Ruff | Style, imports, simple bugs |
| CI | GitHub Actions | Lint, tests with coverage, behave, lab tests, Docker build + `/healthz` |

## Known limitations

- **Vercel demo persistence.** Serverless disk is temporary; the demo uses signed-cookie
  snapshots. A real deployment needs PostgreSQL.
- **Automatic notifications.** Email/WhatsApp auto-send requires SMTP or API credentials.
  Without them the app generates one-click links.
- **No database migrations.** `db.create_all()` creates missing tables but does not alter
  existing ones. A production version should use Alembic.
- **One active server per room.** Multiple TAs serving one queue at the same time is future
  work.
- **Polling, not WebSockets.** A few seconds is acceptable for a queue and much simpler to
  operate.
- **No SSO.** Staff use a shared password or an individual account; institutional SSO is
  future work.
