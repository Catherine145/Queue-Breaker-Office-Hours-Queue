# Sprint Planning worksheet — Student Services App

**Lab:** Week 3 · Sprint Planning simulation  
**Team:** QueueFlow  
**Sprint:** Simulation Sprint 1, 2 weeks

## Roles in the simulation

| Role | Member |
| --- | --- |
| Product Owner | Member A |
| Scrum Master | Member B |
| Developers | Member C, Member D, Member E |
| Observer | Member E (also developer; filled the checklist at the end) |

## Sprint Goal

> By the end of this Sprint, a student can log in and see this week’s timetable and current
> grades, so that they stop checking paper notices and WhatsApp screenshots.

## Capacity

| Member | Days |
| --- | ---: |
| Member A | 4 |
| Member B | 4 |
| Member C | 3 |
| Member D | 5 |
| Member E | 4 |
| **Raw** | **20 person-days** |
| **Buffer (20%)** | **4** |
| **Planned capacity** | **16 person-days** |

## Selected items before the twist

| ID | Item | Size |
| --- | --- | ---: |
| SSA-1 | Log in with university account | M (3) |
| SSA-2 | See this week’s timetable | M (3) |
| SSA-3 | Navigation menu on every page | S (1) |
| SSA-6 | Reset password | S (1) |
| SSA-7 | Log out safely on shared computers | S (1) |
| SSA-8 | Search the course catalogue | M (3) |
| SSA-10 | Export the enrolment report | M (3) |
| | **Total** | **15** |

## The twist

At minute 20 the instructor announced: *grades will be published next week; students need
the grades page (SSA-4) sooner.*

**Decision:** the team changed the Sprint Goal to include current grades and swapped
SSA-8 (search) and SSA-10 (export) out of the Sprint. SSA-4 is L (5), so the new total is
15 − 3 − 3 + 5 = **14 person-days**, still inside capacity.

The Product Owner reordered the backlog: SSA-4 moved above SSA-8 and SSA-10. The Developers
agreed that removing search and export did not break the goal; both remain in the backlog
for the next Sprint.

## Final selection

| ID | Item | Size | Owner |
| --- | --- | ---: | --- |
| SSA-1 | Log in with university account | 3 | Member B |
| SSA-2 | See this week’s timetable | 3 | Member C |
| SSA-3 | Navigation menu on every page | 1 | Member E |
| SSA-4 | See current grades | 5 | Member A |
| SSA-6 | Reset password | 1 | Member D |
| SSA-7 | Log out safely on shared computers | 1 | Member E |
| | **Total planned** | **14** | |

## Task breakdown (one day or less)

| Story | Tasks | Owner |
| --- | --- | --- |
| SSA-1 | Design login screen; build form and validation; mock university login; error messages; unit tests; review and merge | Member B |
| SSA-2 | Timetable API mock; week view; empty state; mobile layout; tests | Member C |
| SSA-3 | Shared layout; active menu state; accessibility check | Member E |
| SSA-4 | Grades data model; term selector; grades table; missing-grade state; tests | Member A |
| SSA-6 | Reset request form; token mock; confirmation message; tests | Member D |
| SSA-7 | Logout route; clear session; redirect; test on shared browser | Member E |

**Number of tasks:** 21. Every task is estimated at half a day or less.

## Observer checklist

| Question | Yes/No | Note |
| --- | --- | --- |
| One Sprint Goal that describes value for a user? | Yes | Rewritten after the twist |
| PO ordered the work; Developers chose how much? | Yes | Developers removed SSA-8 and SSA-10 |
| Stayed within capacity? | Yes | 14 of 16 person-days |
| Tasks of one day or less? | Yes | 21 tasks |
| Timeboxes respected? | Yes | Planning finished in 28 minutes |
| Every member spoke? | Yes | Observer confirmed |

## Reflection

The twist was useful because it forced the team to protect the Sprint Goal instead of
defending the original list. The first goal was a list of features (“login, timetable,
navigation”); the second goal explains why the student cares. We also learned that the PO
should not vote during estimation; in the simulation the PO’s first estimate anchored the
Developers until the SM asked for a re-vote.
