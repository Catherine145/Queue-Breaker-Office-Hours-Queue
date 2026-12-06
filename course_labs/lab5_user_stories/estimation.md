# Week 4 — INVEST check and Planning Poker

**Team:** Group 1 · **PO:** role rotates at Sprint 3 · **SM:** role rotates at Sprint 3  
**Scale:** Fibonacci 1, 2, 3, 5, 8, 13. Points are relative size, not hours.

## INVEST table

I = Independent · N = Negotiable · V = Valuable · E = Estimable · S = Small · T = Testable

| Story | I | N | V | E | S | T | Note |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | --- |
| US01 Open session | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| US02 Close session | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| US03 See if open | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| US04 Join with topic | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Duplicate rule split out to US05 |
| US05 Prevent duplicates | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Depends on US04; still independently testable |
| US06 Live position | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| US07 Wait estimate | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Formula written in the story |
| US08 Instructor waiting list | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| US09 Call next | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Refused case included |
| US10 Mark done | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| US11 See my status | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| US12 Session history | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Tagging split out to US14 |
| US13 Leave queue | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Owner check added after feedback |
| US14 Tags and FAQ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | One story for tag + FAQ was too big; kept at 5 |
| US15 Anonymous mode | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Instructor must still see the real name |

No story is above 5 points. The 13-point column is reserved for work that must be split
before it enters a Sprint.

## Planning Poker record

| Story | Round 1 votes | Round 2 votes | Final | Main discussion |
| --- | --- | --- | ---: | --- |
| US01 | 2, 3, 3, 5, 3 | — | 3 | Validation and the student link |
| US02 | 2, 3, 2, 3, 2 | — | 2 | One state change plus the final queue |
| US03 | 2, 3, 2, 2, 3 | — | 2 | Open and recent-closed lists |
| US04 | 5, 5, 8, 5, 5 | — | 5 | Name, topic, tag, anonymous |
| US05 | 3, 5, 3, 3, 5 | — | 3 | Exact match vs normalised name |
| US06 | 3, 3, 5, 3, 3 | — | 3 | Polling vs a manual refresh |
| US07 | 5, 8, 5, 5, 3 | — | 5 | The formula must be visible on two pages |
| US08 | 3, 3, 2, 3, 3 | — | 3 | Anonymous name on the instructor page |
| US09 | 3, 3, 3, 5, 3 | — | 3 | Blocked while someone is serving |
| US10 | 3, 2, 3, 3, 3 | — | 3 | Finish time and position recalculation |
| US11 | 2, 2, 3, 2, 2 | — | 2 | Four status labels |
| US12 | 3, 5, 3, 3, 3 | 3, 3, 3, 3, 3 | 3 | Scope cut: no tagging in this story |
| US13 | 3, 5, 3, 3, 5 | — | 3 | Owner check is small once the session stores the entry id |
| US14 | 5, 8, 5, 5, 8 | 5, 5, 8, 5, 5 | 5 | FAQ counts only Done entries |
| US15 | 5, 8, 5, 8, 5 | 5, 5, 5, 5, 5 | 5 | Privacy vs the instructor's need to run the session |
| **Total** | | | **50** | |

The PO did not vote. The SM revealed the cards together; when the spread was more than one
step (US12, US14, US15), the highest and lowest voters explained their reasoning and the
team voted again.

## Estimate rationale

- **2 points:** a small state display or one transition with one edge case (US02, US03,
  US11).
- **3 points:** one clear feature with validation and a couple of states (US01, US05, US06,
  US08, US09, US10, US12, US13).
- **5 points:** business logic that crosses the UI, the route and the tests (US04, US07,
  US14, US15).
- **8 or 13:** not used. Anything that looked like an 8 was split; for example the original
  “manage the whole queue” story became US06, US09 and US10.

## Reflection

The most useful discussion was US15. One developer estimated 8 because “privacy is hard”,
while another estimated 5 because the app already had a `public_name` property. We
re-read the story, saw that the instructor still needs the real name, and agreed on 5. The
estimation changed because the team understood the scope better, not because someone
pushed for a lower number.

US05 was underestimated in practice: the original 3 points assumed an exact-name check.
The Sprint 2 review showed that spaces and case mattered, so the story was carried and
finished in Sprint 3. The estimate was not changed; the scope was clarified.
