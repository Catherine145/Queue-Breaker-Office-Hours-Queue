# Course Labs

All four Agile Software Engineering labs and their original PDF sheets, organized in one place.

| Folder | Topic | What is inside |
| --- | --- | --- |
| [`lab_assignment_pdfs/`](lab_assignment_pdfs/) | Assignment sheets | Original Lab 4–7 PDFs + combined [`All_Labs_4_to_7_Instructions.pdf`](lab_assignment_pdfs/All_Labs_4_to_7_Instructions.pdf) |
| [`lab4_sprint_planning/`](lab4_sprint_planning/README.md) | Sprint Planning & Jira | Planning worksheet, Jira board/WIP limits setup, WIP multitasking experiment |
| [`lab5_user_stories/`](lab5_user_stories/README.md) | User Stories & Estimation | Story map (`story-map.png`), top 6 stories, INVEST + Planning Poker table, forecast |
| [`lab6_static_analysis/`](lab6_static_analysis/README.md) | Static Analysis & Refactoring | Grades kata, `legacy_fees.py` (before) vs `fees.py` (after), Ruff/Pylint findings |
| [`lab7_tdd_and_bdd/`](lab7_tdd_and_bdd/README.md) | TDD, BDD & Refactoring | Registration TDD kata, Gherkin scenarios, `legacy_invoice.py` vs `invoice.py` |

## Run the lab tests

```powershell
# Lab 6 — Static analysis
cd course_labs/lab6_static_analysis
..\..\.venv\Scripts\python.exe -m pytest -q

# Lab 7 — TDD & BDD
cd ..\lab7_tdd_and_bdd
..\..\.venv\Scripts\python.exe -m pytest -q
..\..\.venv\Scripts\python.exe -m behave
```
