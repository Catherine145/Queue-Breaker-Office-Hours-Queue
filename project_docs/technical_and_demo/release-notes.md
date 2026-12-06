# Release notes — v1.0

**Release date:** 4 December 2026  
**Tag:** `v1.0` (create it on the final commit with `git tag v1.0`)

## What is in this release

Office Hours Queue lets an instructor open a session, students join with a topic, and
everyone sees a live position and wait estimate. The instructor calls the next student,
marks them done, and closes the session; closed sessions stay in history and completed
questions feed Past Q&As.

The deployed version also includes an operations layer for real office hours:

| Area | Included |
| --- | --- |
| Session lifecycle | Open, close, update service time, export CSV |
| Queue | Join, duplicate prevention, live position, wait estimate, leave queue |
| Instructor | Password-protected workspace, waiting list, call next, done, no-show, remove |
| Records | History, session stats, Past Q&As with tags and answers |
| Privacy | Anonymous mode; public pages hide the name, staff still see it |
| Calendar | Public month/list view, available days, days off, urgent off |
| Alerts | Booking alerts and cancellation notices; one-click email/WhatsApp links |
| Staff | Individual staff accounts with roles and password hashes |
| Live updates | Small JSON endpoint and automatic page refresh when the queue changes |

**Course scope:** all 50 story points accepted. MVP (US01–US12) was accepted at the end of
Sprint 3; the three feedback stories (US13–US15) shipped in Sprint 4. The operations layer
is a post-MVP extension for the deployed demo, not part of the original 15-story backlog.

## Key rules

- One active place per student per open queue, compared on `name_key` (trimmed,
  whitespace-collapsed, casefolded name) and Student ID.
- Estimated wait = position × average service minutes.
- Only the serving student can be marked done or no-show.

## Verification at release

| Check | Result |
| --- | --- |
| `pytest` | 83 passed, 87% overall coverage |
| `queue_logic.py` coverage | 95% |
| `behave` | 10 scenarios / 48 steps passed |
| `ruff check web_app app_tests bdd_scenarios seed.py wsgi.py` | clean |
| Docker image | builds and answers `/healthz` in CI |
| Static analysis lab | 23 tests passed |
| TDD/BDD lab | 11 tests passed, 100% coverage; 7 behave scenarios |
| Live app | <https://office-hours-queue-vert.vercel.app> |

## Known limitations

- **Vercel demo persistence:** serverless disk is temporary, so the demo keeps edits in a
  signed cookie. A real deployment should use PostgreSQL (Render + Neon).
- **Notifications:** automatic email/WhatsApp sending requires `SMTP_*` or
  `WHATSAPP_API_*` credentials. Without them the app generates one-click links.
- **Migrations:** `db.create_all()` creates missing tables but does not alter existing
  ones. A production version should use Alembic.
- **One active server per room:** multiple TAs serving one queue at the same time is future
  work.
- **Polling, not WebSockets:** the page checks for changes every few seconds; this is
  enough for a queue and much simpler to operate.
- **No SSO:** staff use a shared password or an individual staff account.

## Upgrade notes

If an older `instance/office_hours.db` exists, run `python seed.py --reset` for the demo,
or delete the file and let `create_app()` create the new schema. Do not reuse an old
database with a different schema.
