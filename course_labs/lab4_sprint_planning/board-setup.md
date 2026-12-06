# Jira board setup — Student Services App

**Project:** Student Services App (SSA) · Scrum · team-managed  
**Board columns:** To Do → In Progress → In Review → Done

## 1. Backlog

- Epic: `Student Services App — MVP`.
- 12 stories (SSA-1 … SSA-12), each linked to the epic.
- Order follows the Product Owner’s priority; SSA-1 to SSA-5 are at the top.
- Each story has a size label for the lab (S/M/L) and a story point later in Week 4.

## 2. Sprint

- Sprint 1 is active, 2 weeks.
- Sprint goal is pasted into the Sprint field (not only in a description):

> By the end of this Sprint, a student can log in and see this week’s timetable and current
> grades, so that they stop checking paper notices and WhatsApp screenshots.

- Every selected story has subtasks from `planning.md`, and every subtask has an owner.

## 3. Columns and WIP limits

| Column | Limit | Reason |
| --- | ---: | --- |
| To Do | none | The Sprint backlog is already limited by capacity |
| In Progress | 4 | Team size − 1; forces pairing and finishing |
| In Review | 2 | Reviews must not pile up |
| Done | none | — |

**WIP policy:** *If In Progress is full, nobody starts new work; we help finish or review
an item instead.*

The capstone team used the same policy in every Sprint.

## 4. Swimlanes

- Daily stand-up: **Group by Assignee**.
- Sprint Review: **Group by Epic / Parent**.
- The “over the limit” screenshot is taken by dragging five subtasks into In Progress,
  capturing the highlighted count, then moving them back.

## 5. Screenshots to capture

The actual images are not committed. Capture them from the team’s Jira site:

1. `backlog.png` — backlog with the epic, 12 stories and order.
2. `sprint.png` — active Sprint with the goal and subtasks.
3. `board-assignee.png` — swimlanes grouped by assignee.
4. `board-over-limit.png` — In Progress column over its limit.
5. `planning.jpg` — photo of the completed worksheet.

The Jira menu names change over time. If a menu is different, search the Jira help for the
same words (“column limit”, “swimlanes”, “group by”).
