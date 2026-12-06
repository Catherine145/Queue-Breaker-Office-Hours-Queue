# Week 4 — Top 6 stories with acceptance criteria

**Project:** Office Hours Queue  
**Product Owner:** the team member holding the PO role  
**Scope:** the top six stories in the ordered backlog (US01–US06). The full 15-story
backlog is in [`../project/backlog.md`](../project/backlog.md).

## US01 — Open an office-hours session

**As an instructor**, I want to open an office-hours session so that students can join the
queue.  
**Points:** 3

```gherkin
Scenario: Open a valid session
  Given I am on the "Start a session" page
  When I enter "SET 312", "Course Instructor", "Room B204" and 8 minutes
  Then the session is created with status Open
  And the instructor page shows the student link

Scenario: Refuse a session without a course
  Given I am on the "Start a session" page
  When I leave the course empty and submit
  Then I see "Course name and instructor are required."
  And no session is created
```

## US02 — Close an office-hours session

**As an instructor**, I want to close an office-hours session so that no new students can
join.  
**Points:** 2

```gherkin
Scenario: Close a session with waiting students
  Given a session is open with two students waiting
  When the instructor closes the session
  Then the session status becomes Closed
  And both waiting entries become Left

Scenario: Refuse a join after closing
  Given the session is closed
  When a student tries to join
  Then the request is rejected with "closed"
```

## US03 — See whether office hours are open

**As a student**, I want to see whether office hours are open so that I know whether I can
join.  
**Points:** 2

```gherkin
Scenario: An open session is visible
  Given one session is open
  When I open the home page
  Then the session is listed with an Open badge

Scenario: A closed session is in recent history
  Given one session is closed
  When I open the home page
  Then the session is listed under recent history with a Closed badge
```

## US04 — Join the queue with a topic

**As a student**, I want to join the queue with a short topic so that the instructor knows
what I need help with.  
**Points:** 5

```gherkin
Scenario: Join an empty queue
  Given an open session with 8 minutes per student
  When I join with the name "Student A" and topic "Lab 4 timing"
  Then I am at position 1
  And my estimated wait is 8 minutes

Scenario: Refuse an empty topic
  Given an open session
  When I join with a name but no topic
  Then I see "Please add a short topic so the instructor knows what you need."
  And no entry is created
```

## US05 — Prevent duplicate active entries

**As the system**, I want to prevent a student from joining an open queue more than once
so that queue positions remain fair.  
**Points:** 3

```gherkin
Scenario: Refuse an exact duplicate
  Given "Student B" is waiting in the queue
  When "Student B" tries to join again
  Then the request is rejected with "already in this queue"
  And there is still 1 waiting entry

Scenario: Refuse a duplicate with different case and spaces
  Given "Student B" is waiting in the queue
  When " student b " tries to join again
  Then the request is rejected with "already in this queue"
  And the original entry is unchanged
```

## US06 — See a live queue position

**As a student**, I want to see my live position in the queue so that I know when my turn
is approaching.  
**Points:** 3

```gherkin
Scenario: Position moves up after a student leaves
  Given "Student B" and "Student A" are waiting in that order
  When "Student B" leaves the queue
  Then "Student A" is at position 1

Scenario: Position moves up after the instructor marks a student done
  Given "Student B" is being served and "Student A" is waiting
  When the instructor marks "Student B" done
  Then "Student A" is at position 1
```

## INVEST check

All six stories are independent enough to enter a Sprint in any order, except US05 and
US07, which depend on US04. Each has a happy path and a refused or edge scenario, and each
was estimated by the team. US02 was split from a larger “manage session” story; US05 was
split from US04 so that the duplicate rule could be rejected and reworked on its own.
