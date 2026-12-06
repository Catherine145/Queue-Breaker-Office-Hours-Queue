# WIP experiment — the multitasking name game

**Date:** Week 3 lab  
**Worker / timekeeper:** Member C / Member D, then swapped  
**Items used:** ALPHA, BETA, GAMMA, DELTA (4 sample labels, no personal names)

## Results

| Round | First name finished after (s) | Average time per name (s) | Total time (s) |
| --- | ---: | ---: | ---: |
| 1 — all four at once (WIP 4) | 18 | 20.5 | 82 |
| 2 — one at a time (WIP 1) | 7 | 8.0 | 32 |

The times were measured with a phone stopwatch in the lab. The numbers will differ on
another day; what matters is the pattern, not the exact seconds.

## Reflection

1. **Which round delivered the first name earlier?** Round 2, after 7 seconds instead of
   18. A customer does not care how many items are “almost done”; they care when their
   item is finished.
2. **Was the total time different?** Yes: 32 seconds instead of 82. Switching between four
   names caused extra thinking time and a few corrected letters. The work itself was the
   same; the coordination cost was not.
3. **Little's Law:** average cycle time = average WIP ÷ average throughput. At the same
   team size, a lower WIP means less work waiting in the system and a shorter average time
   from start to finish. The experiment is a physical version of that equation.
4. **What it means for our Jira board:** do not start a fifth task when four are already in
   progress. Finish or review something first. This is why our In Progress limit is 4 and
   our In Review limit is 2.

## Team WIP policy

> **If In Progress is full, nobody starts new work; we help finish or review an item
> instead.**

The SM checks the column counts at the daily check-in. A full In Review column is a signal
to stop coding and review, not a reason to open another column.
