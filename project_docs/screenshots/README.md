# App screenshots

These screenshots were captured from the running app with a clean demo database
(`python seed.py --reset`) using headless Chrome. They show the current build, not a
mock-up. The main screenshots are 1440 × 810; the home page is 1440 × 1000 and the mobile
ticket is 390 × 844.

| File | Page |
| --- | --- |
| [`home.png`](home.png) | Home page: open rooms, live counts, and the role choice |
| [`student-portal.png`](student-portal.png) | Student Portal: open rooms, wait estimates, and search |
| [`student-queue.png`](student-queue.png) | Seeded student queue: serving student, waiting list, and positions |
| [`join-form.png`](join-form.png) | Join form: Student ID, name, optional phone, topic, and category |
| [`student-ticket.png`](student-ticket.png) | Live ticket: position, estimated wait, and leave-queue control |
| [`student-ticket-mobile.png`](student-ticket-mobile.png) | Mobile ticket at 390 × 844 |
| [`instructor-login.png`](instructor-login.png) | Protected TA / Instructor sign-in |
| [`instructor-dashboard.png`](instructor-dashboard.png) | Instructor / TA hub: active rooms, alerts, calendar, and staff accounts |
| [`instructor.png`](instructor.png) | Session view: now serving, waiting list, and queue actions |
| [`schedule.png`](schedule.png) | Public calendar: month grid, availability, and days off |
| [`history.png`](history.png) | History of closed sessions with joined / served / left counts |
| [`faq.png`](faq.png) | Past Q&As built from tags and answers on completed entries |

## Regenerate the public screenshots

```powershell
python seed.py --reset
flask --app web_app.app run
# in a second terminal, with the app still running:
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --headless=new `
  --window-size=1440,1000 --screenshot=project_docs\screenshots\home.png `
  http://127.0.0.1:5000/
```

For the signed-in pages, use the live app or a local Chrome session and sign in with the
demo staff password. The default local passwords are `INST2026` (instructor) and `TA2026`
(TA); set `INSTRUCTOR_PASSWORD` and `TA_PASSWORD` in production.

The Jira and GitHub screenshots still have to come from the team's own accounts; see
[`../agile_process/jira-guide.md`](../agile_process/jira-guide.md).
