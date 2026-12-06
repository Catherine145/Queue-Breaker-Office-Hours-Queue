# Submission checklist

A quick map from the course requirements to the files that satisfy them.

## Product and code

- [x] Working app: `web_app/`, `seed.py`, `wsgi.py`, [`architecture.md`](architecture.md)
- [x] Tests (TDD): `app_tests/`, 83 passed, 87% coverage
- [x] BDD: `bdd_scenarios/queue.feature`, 10 scenarios / 48 steps
- [x] Linter clean on app code: `ruff check web_app app_tests bdd_scenarios seed.py wsgi.py`
- [x] Docker: `Dockerfile`, `docker-compose.yml`
- [x] CI: `.github/workflows/ci.yml` (lint, tests, behave, labs, Docker health check)
- [x] Free deployment files: `wsgi.py`, `render.yaml`, `Procfile`, [`deploy.md`](deploy.md)
- [x] Staff authentication, individual staff accounts, and a protected workspace
- [x] Public calendar with available days, days off, and urgent off
- [x] Email / WhatsApp alert links for bookings and cancellations
- [x] CSV export, Student ID lookup, and a searchable Past Q&As page

## Agile process

- [x] Vision: [`../agile_process/vision.md`](../agile_process/vision.md)
- [x] 15 INVEST stories with points and acceptance criteria: [`../agile_process/backlog.md`](../agile_process/backlog.md)
- [x] Jira import file: [`../agile_process/jira-import.csv`](../agile_process/jira-import.csv), 15 rows / 50 points
- [x] Five Sprint goals, reviews and retro actions: [`../agile_process/sprints.md`](../agile_process/sprints.md)
- [x] Velocity and burndown: [`../agile_process/velocity.md`](../agile_process/velocity.md)
- [x] Rotated PO/SM: [`../agile_process/sprints.md`](../agile_process/sprints.md)
- [x] Definition of Done / Ready: [`../agile_process/definition-of-done.md`](../agile_process/definition-of-done.md)

## Evidence and presentation

- [x] User feedback from three users: [`../agile_process/feedback.md`](../agile_process/feedback.md)
- [x] Demo script: [`demo-script.md`](demo-script.md)
- [x] Silent English demo video: [`../demo/Office_Hours_Queue_Demo.mp4`](../demo/Office_Hours_Queue_Demo.mp4)
- [x] Demo caption script: [`../demo/demo-captions.md`](../demo/demo-captions.md)
- [x] App screenshots: [`../screenshots/`](../screenshots/README.md)
- [x] Editable Word report: [`../report/Office_Hours_Queue_Report.docx`](../report/Office_Hours_Queue_Report.docx)
- [x] Presentation: [`../presentation/Office_Hours_Queue_Presentation.pptx`](../presentation/Office_Hours_Queue_Presentation.pptx)
- [x] Release notes: [`release-notes.md`](release-notes.md)
- [ ] Jira screenshots — capture from the team's Jira site with [`../agile_process/jira-guide.md`](../agile_process/jira-guide.md)
- [ ] GitHub Actions run and pull-request list — capture after pushing the real repo
- [ ] Real repository and Jira URLs — replace the placeholders in
      [`../../README.md`](../../README.md)

## Lab folders

- [x] Sprint planning: [`../../course_labs/lab4_sprint_planning/README.md`](../../course_labs/lab4_sprint_planning/README.md)
- [x] User stories: [`../../course_labs/lab5_user_stories/README.md`](../../course_labs/lab5_user_stories/README.md)
- [x] Static analysis: [`../../course_labs/lab6_static_analysis/README.md`](../../course_labs/lab6_static_analysis/README.md)
- [x] TDD/BDD: [`../../course_labs/lab7_tdd_and_bdd/README.md`](../../course_labs/lab7_tdd_and_bdd/README.md)

## Before submitting

1. Run the commands in the root README and confirm the counts.
2. Run `pytest` and `behave` inside `course_labs/lab6_static_analysis/` and `course_labs/lab7_tdd_and_bdd/`.
3. Replace the team-name placeholders in the report title page and Appendix C.
4. Replace the placeholder URLs and capture the Jira/GitHub evidence.
5. Create the `v1.0` tag after the last commit: `git tag v1.0`.
6. Do not include `.venv/`, `instance/`, `__pycache__/` or `.coverage` in the archive.
