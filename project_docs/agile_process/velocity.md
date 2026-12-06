# Velocity and burndown

Sprint 0 is a setup Sprint; its process tasks carry 0 story points, so it is not included
in the velocity calculation. The first measured velocity is Sprint 1.

## Velocity

| Sprint | Dates | Planned | Accepted | Carried | Main reason for the gap |
| --- | --- | ---: | ---: | ---: | --- |
| Sprint 1 | 9–13 Nov 2026 | 13 | 13 | 0 | — |
| Sprint 2 | 16–20 Nov 2026 | 16 | 13 | 3 | US05 rejected: duplicate names with different case |
| Sprint 3 | 23–27 Nov 2026 | 11 | 11 | 0 | US05 carried in and completed |
| Sprint 4 | 30 Nov–4 Dec 2026 | 13 | 13 | 0 | — |
| **Total** | | **53** | **50** | | |

Average velocity = (13 + 13 + 11 + 13) ÷ 4 = **12.5 points per Sprint**.

The team planned 16 points in Sprint 2 and finished 13. After that, planning used 11–13
points, which matched the measured capacity better.

```text
Points
 16 |          ##
 14 | ##       ##       ##       ##
 12 | ##       ##       ##       ##
 10 | ##       ##       ##       ##
  8 | ##       ##       ##       ##
  6 | ##       ##       ##       ##
  4 | ##       ##       ##       ##
  2 | ##       ##       ##       ##
  0 +---S1-----S2-------S3-------S4---
         13       13       11       13   accepted
         13       16       11       13   planned
```

## Burndown — Sprint 4

The Sprint 4 burndown uses the story points remaining at the end of each day. The team
did not work on Sunday, so the line is flat there.

| Day | Date | Remaining | Done that day |
| --- | --- | ---: | --- |
| Start | 29 Nov | 13 | Sprint planning |
| 1 | 30 Nov | 13 | US13 task breakdown |
| 2 | 1 Dec | 10 | US13 accepted |
| 3 | 2 Dec | 7 | US14 policy and FAQ tests |
| 4 | 3 Dec | 3 | US15 public/API tests |
| 5 | 4 Dec | 0 | US15 accepted, release review |

```text
Remaining points
13 |*
12 |*
11 |*
10 |  *
 9 |  *
 8 |  *
 7 |    *
 6 |    *
 5 |    *
 4 |    *
 3 |      *
 2 |      *
 1 |      *
 0 |        *
   +-----------
    M T W T F
```

## How the numbers were kept honest

- A story counted as accepted only when the PO accepted it in the Sprint Review.
- A rejected story stayed in the backlog with its original points; it was not counted as
  velocity in the Sprint where it failed.
- US05 was carried from Sprint 2 to Sprint 3 and counted once, in Sprint 3.
- The Jira Sprint report and the burndown chart are the source for these numbers. The
  screenshots still need to be captured from the live Jira project; see
  [`jira-guide.md`](jira-guide.md).

## Forecast for the remaining backlog

At the start of Sprint 4, the remaining backlog was 13 points (US13–US15). At the measured
average of 12.5 points per Sprint, that is **1.04 Sprints**, so the team planned one
Sprint. The forecast was correct: all 13 points were accepted.
