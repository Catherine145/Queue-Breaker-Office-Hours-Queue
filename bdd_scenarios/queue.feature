Feature: Office hours queue
  As a student
  I want to join the office hours queue and see my place
  So that I can wait somewhere comfortable and come back on time

  Background:
    Given an open office hours session for "SET 312" with 8 minutes per student

  Scenario: A student joins an empty queue
    When "Student A" joins with topic "Lab 4 timing"
    Then "Student A" should be at position 1
    And her estimated wait is 8 minutes

  Scenario: The second student waits longer
    Given "Student B" joins with topic "Pointer arithmetic"
    When "Student A" joins with topic "Lab 4 timing"
    Then "Student A" should be at position 2
    And her estimated wait is 16 minutes

  Scenario: A student cannot hold two places
    Given "Student B" joins with topic "Pointer arithmetic"
    When "Student B" tries to join again with topic "Another question"
    Then the request is rejected with "already in this queue"
    And there should be 1 waiting entries

  Scenario: A closed session refuses new students
    Given the session is closed
    When "Student A" tries to join with topic "Lab 4 timing"
    Then the request is rejected with "closed"
    And there should be 0 waiting entries

  Scenario: The instructor calls the next student
    Given "Student B" joins with topic "Pointer arithmetic"
    And "Student A" joins with topic "Lab 4 timing"
    When the instructor calls the next student
    Then "Student B" is being served
    And "Student A" should be at position 1

  Scenario: Marking a student done clears the queue
    Given "Student B" joins with topic "Pointer arithmetic"
    When the instructor calls the next student
    And the instructor marks the current student done
    Then the queue should be empty

  Scenario: A student leaves the queue
    Given "Student B" joins with topic "Pointer arithmetic"
    And "Student A" joins with topic "Lab 4 timing"
    When "Student A" leaves the queue
    Then "Student A" should not be in the waiting list
    And "Student B" should be at position 1

  Scenario Outline: The estimate follows the average service time
    Given an open office hours session for "SET 312" with <minutes> minutes per student
    When "Student A" joins with topic "Lab 4 timing"
    Then her estimated wait is <wait> minutes

    Examples:
      | minutes | wait |
      | 5       | 5    |
      | 10      | 10   |
      | 15      | 15   |
