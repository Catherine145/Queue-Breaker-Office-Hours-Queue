# Sprints

The project ran for five one-week Sprints. Sprint 0 was setup; Sprints 1–4 delivered the
product. The team had five members and rotated the PO and SM roles once, at the start of
Sprint 3.

| Sprint | Goal | Planned | Accepted | Result |
| --- | --- | ---: | ---: | --- |
| 0 | Approved idea, repository, backlog and quality bar | 0 | 0 | Setup accepted |
| 1 | One end-to-end slice: open a session and join it | 13 | 13 | All stories accepted |
| 2 | A live queue with position, estimate and instructor actions | 16 | 13 | US05 rejected and carried |
| 3 | Complete the MVP and test it with three users | 11 | 11 | MVP accepted |
| 4 | Improve from feedback and release v1.0 | 13 | 13 | All stories accepted |

## Roles

| Sprints | Product Owner | Scrum Master |
| --- | --- | --- |
| 0–2 | Member A | Member B |
| 3–4 | Member C | Member D |

Member E owned CI/CD and test quality in every Sprint. Everyone developed and reviewed.

## Sprint 0 — setup

**Goal:** by the end of the Sprint the team has an approved product choice, a shared
repository, a prioritised backlog and one agreed quality bar.

**Work:** team registration, GitHub repository, Jira project, vision, Definition of Done,
story map, stack choice and the first CI workflow. Setup work carries no story points.

**Review:** the instructor approved idea #4 and asked for the wait estimate to be written
as a formula. US07 was updated before Sprint 1.

**Retro action:** create the CI workflow before the first feature branch, not after it.

## Sprint 1 — walking skeleton

**Goal:** an instructor can open a session and a student can join it with a topic and see a
numbered place.

**Stories:** US01 (3), US03 (2), US04 (5), US08 (3) = 13 points.

**Review:** all four stories accepted. US04 needed a clearer empty-topic message, fixed
during the review. The demo showed the home page, the join form and the instructor list.

**Retro action:** add a “How to test” section to the pull-request template.

## Sprint 2 — live queue

**Goal:** an instructor can run a whole session while students see their position and wait
estimate update.

**Stories:** US02 (2), US05 (3), US06 (3), US07 (5), US09 (3) = 16 points.

**Review:** US02, US06, US07 and US09 accepted. **US05 rejected:** “Student A” and
“student a ” could both join because the check compared exact names. US05 returned to the
backlog and was carried to Sprint 3.

**Retro action:** write a failing test for the refused case before fixing the rule.

## Sprint 3 — MVP and feedback

**Goal:** the full MVP is usable end to end and three real users have tried it.

**Stories:** US05 (3, carried), US10 (3), US11 (2), US12 (3) = 11 points.

**Review:** all four stories accepted, so all 12 MVP stories (37 points) were complete. The
three user sessions produced the feedback stories for Sprint 4.

**Retro action:** book user feedback earlier in the next project; do not leave it to the
last delivery Sprint.

## Sprint 4 — feedback and release

**Goal:** students can leave a queue, hide their name and see common questions; release
`v1.0`.

**Stories:** US13 (3), US14 (5), US15 (5) = 13 points.

**Review:** all three stories accepted. The final regression passed and the release was
tagged `v1.0`.

**Retro action:** run a second feedback round after the fixes and keep one Sprint of slack
for feedback-driven changes.

## What the reviews changed

- US05 was rejected once. The fix normalised whitespace and case before comparing names.
- US04, US12 and US14 were split when they mixed two outcomes in one story.
- The last Sprint was driven by user feedback, not by new feature ideas.
