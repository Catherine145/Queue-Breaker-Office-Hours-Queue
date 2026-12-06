# Jira setup and evidence guide

The repository contains the backlog and the process notes, but it cannot contain a real
Jira screenshot. A screenshot has to be captured from the team's own Jira site. This guide
is the shortest path from an empty Jira project to the evidence the brief asks for.

## 1. Create the project

1. Create a **Scrum** project (team-managed is fine).
2. Name: `Office Hours Queue`. Key: `OHQ`.
3. Invite every member, the instructor and the TA.
4. Create an epic: `Office Hours Queue — MVP`.

## 2. Import the backlog

1. Open **Backlog** and use **Create** or the CSV importer.
2. Import [`jira-import.csv`](jira-import.csv).
3. Map the columns:
   - `Summary` → Summary
   - `Description` → Description
   - `Story Points` → Story point estimate
   - `Priority` → Priority
   - `Sprint` → Sprint (create the Sprint if Jira asks)
   - `Labels` → Labels
4. Add the epic to every story (`Parent` / `Epic Link`).
5. Check the order: US01–US12 above the MVP line, US13–US15 below it.

If the CSV importer rejects a column, import the 15 rows with Summary, Description and
Story Points first, then set the Sprint and Priority by hand. Do not spend the lab fighting
the importer.

## 3. Create the five Sprints

| Sprint | Dates | Goal |
| --- | --- | --- |
| Sprint 0 | 2–6 Nov 2026 | Setup, backlog, repository, definition of done |
| Sprint 1 | 9–13 Nov 2026 | Walking skeleton: open, join, see the queue |
| Sprint 2 | 16–20 Nov 2026 | Run a live queue: close, call next, wait estimate |
| Sprint 3 | 23–27 Nov 2026 | Complete the MVP and collect feedback |
| Sprint 4 | 30 Nov–4 Dec 2026 | Feedback stories and release `v1.0` |

Put the Sprint goal in the Sprint field before starting it. A Sprint without a goal does
not show the process evidence the rubric asks for.

## 4. Board and WIP limits

Columns: **To Do → In Progress (max 4) → In Review (max 2) → Done**.

- Group by assignee for the daily stand-up screenshot.
- Group by epic for the Sprint Review screenshot.
- Add one task per story, each one day or less, and assign a volunteer.
- The WIP policy is in [`sprints.md`](sprints.md): if In Progress is full, help finish or
  review instead of starting new work.

To capture the over-limit screenshot, drag five subtasks into In Progress, take the
screenshot (Jira highlights the count), then move them back. This is evidence of the
policy, not a permanent state.

## 5. Evidence to capture

Save these in `project_docs/agile_process/` (or link them from the README):

| File | What must be visible |
| --- | --- |
| `jira-backlog.png` | 15 stories, story points, the MVP label/line, the epic |
| `jira-sprint-1.png` | Active Sprint 1 with the Sprint goal and tasks |
| `jira-board.png` | Swimlanes by assignee, In Review column, WIP limits |
| `jira-board-over-limit.png` | In Progress over its limit |
| `jira-burndown.png` | A Sprint burndown or velocity chart |
| `jira-sprint-2.png` | US05 rejected/returned to the backlog (the honest review) |

Screenshots are intentionally not generated in this repository. A fabricated screenshot
is worse than an honest missing one; capture them from the live project.

## 6. Sprint report and burndown

After each Sprint:

1. Open **Reports → Sprint report** and check the completed and not-completed stories.
2. Open **Reports → Burndown** and capture the chart.
3. Copy the accepted points into `velocity.md`; do not round up a rejected story.
4. Add the review and retro notes to [`sprints.md`](sprints.md).

## 7. Role rotation

- Sprints 0–2: Member A (PO), Member B (SM).
- Sprints 3–4: Member C (PO), Member D (SM).

Change the role in the Jira project members/roles screen at the start of Sprint 3, not at
the end. The board history should show the change before the Sprint 3 stories move.

## 8. What to check before submitting

- [ ] Every story has an estimate and an epic.
- [ ] Every Sprint has a goal and a start/end date.
- [ ] The board has an In Review column and WIP limits.
- [ ] At least one screenshot shows a column over its WIP limit.
- [ ] The burndown or velocity chart is captured.
- [ ] The Sprint 2 review shows US05 rejected and carried.
- [ ] The repository and Jira links in the README are the real ones.
