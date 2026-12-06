# AI Use Log

This project used AI assistance as a productivity tool. Every AI-generated change was reviewed, edited, and verified before being kept.

## Team

- Course: SET 312 Agile Software Engineering
- Project: Queue Breaker (Office Hours Queue), Project No. 30
- Group: G1-2
- Members: Catherine Ehab (192300145), Mohamed Abdallah (192300161), Amir AboElsoud (192300127), Mohamed Gamal (192300114), Nour allah Tamer (192300153)

## Where AI was used

| Area | How AI was used | Human review / verification |
| --- | --- | --- |
| Queue logic planning | Drafted edge cases for duplicate joins, wait estimates, and status changes. | Team reviewed rules against the backlog acceptance criteria and kept the logic in `web_app/queue_logic.py` small and testable. |
| Flask routes / templates | Suggested route structure and Bootstrap layout ideas. | Team tested every flow manually in the browser and with pytest route tests. |
| Tests | Helped draft pytest and behave scenarios. | Team ran `pytest --cov=web_app --cov-report=term-missing` and `behave`; failing or weak tests were fixed. |
| Debugging | Helped explain Windows/Python 3.13 dependency issues and SQLAlchemy pinning. | Confirmed locally by reinstalling requirements and rerunning tests. |
| Documentation | Helped draft README, report, presentation text, and demo captions. | Team checked numbers against actual outputs (83 tests, 87% coverage, 10 BDD scenarios, 48 steps). |
| Demo / presentation assets | Helped script the silent demo and assemble the PPTX/report. | Team reviewed the final MP4, PPTX, and DOCX for accuracy, placeholders, and broken content. |

## What was NOT accepted blindly

- No code was merged without running tests or manual checks.
- No user data or secrets were shared with AI tools.
- UI copy and business rules were adjusted to match the project backlog and feedback.
- Generated text was edited to match the real project state (routes, tests, deployment, and limitations).

## Verification evidence

- `pytest --cov=web_app --cov-report=term-missing` -> 83 passed, 87% total coverage.
- `behave` -> 10 scenarios, 48 steps passed.
- `ruff check web_app app_tests bdd_scenarios seed.py wsgi.py` -> clean.
- Live deployment checked: https://office-hours-queue-vert.vercel.app
- Manual smoke checks: student join, instructor call-next/mark-done, FAQ, history, schedule, CSV export.

## Notes

- The app demo deployment on Vercel uses cookie-backed demo state for convenience; persistent production data should use Render + Neon as documented in `project_docs/technical_and_demo/deploy.md`.
- Release evidence: `project_docs/technical_and_demo/release-notes.md` (v1.0 scope) and the live deployment URL.
