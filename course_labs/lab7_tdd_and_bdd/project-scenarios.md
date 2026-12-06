# Lab 6 — Project scenarios for US04

**Story:** US04 — Join queue with topic  
**As a student** I want to join the queue with a short topic so that the instructor knows
what I need help with.

These scenarios use the same wording as the project feature file so they can be moved
into `features/queue.feature` without rewriting the steps.

```gherkin
Feature: Join the office hours queue

  Background:
    Given an open office hours session for "SET 312" with 8 minutes per student

  Scenario: Join an empty queue
    When "Student A" joins with topic "Lab 4 timing"
    Then "Student A" should be at position 1
    And her estimated wait is 8 minutes

  Scenario: Refuse to join a closed session
    Given the session is closed
    When "Student A" tries to join with topic "Lab 4 timing"
    Then the request is rejected with "closed"
    And there should be 0 waiting entries

  Scenario Outline: Estimate changes with the average service time
    Given an open office hours session for "SET 312" with <minutes> minutes per student
    When "Student A" joins with topic "Lab 4 timing"
    Then her estimated wait is <wait> minutes

    Examples:
      | minutes | wait |
      | 5       | 5    |
      | 10      | 10   |
      | 15      | 15   |
```

The refused case is important because a student should not be able to create a queue
entry after the instructor closes the session. The outline checks the estimate rule
(`position × average service time`) at three different service times instead of only the
default eight minutes.
