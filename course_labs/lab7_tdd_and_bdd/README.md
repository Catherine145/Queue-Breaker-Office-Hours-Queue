# TDD, BDD and refactoring

Code and evidence for the testing exercise: a course-registration kata built test-first, a
Gherkin feature, and a refactored invoice function with characterization tests.

## TDD kata

The tests in [`tests/test_registration.py`](tests/test_registration.py) were written one at
a time, each followed by the smallest change that made it pass. The fifth test covers
dropping a course that was never registered.

```text
python -m pytest -q --cov=registration --cov=invoice --cov-report=term-missing
11 passed
registration.py   20 statements   0 missed   100%
invoice.py        27 statements   0 missed   100%
```

Full output: [`coverage.txt`](coverage.txt).

**Does 100% coverage prove the code is correct?** No. It only proves that every line ran at
least once; a test can run a line with the wrong expected value, and missing business rules
are not lines that coverage can see.

## BDD

[`features/registration.feature`](features/registration.feature) contains the four model
scenarios, the added drop scenario and a scenario outline for three loads. The steps are in
[`features/steps/registration_steps.py`](features/steps/registration_steps.py).

```text
python -m behave
1 feature passed, 0 failed, 0 skipped
7 scenarios passed, 0 failed, 0 skipped
28 steps passed, 0 failed, 0 skipped
```

Full output: [`behave.txt`](behave.txt).

## Invoice refactoring

- Smells and the SOLID principles they break: [`smells.md`](smells.md)
- Characterization tests: [`tests/test_invoice_characterization.py`](tests/test_invoice_characterization.py)
- Refactored code: [`invoice.py`](invoice.py)
- `SiblingPolicy` was added as one class plus one dictionary entry; `make_invoice` itself
  did not change.

| Measure | Before (`legacy_invoice.py`) | After (`invoice.py`) |
| --- | ---: | ---: |
| Cyclomatic complexity of `make_invoice` | 6 | 1 |
| Tests passing | 0 (no tests yet) | 11 |
| Test without writing a file | Not possible | Possible with `FakeWriter` |
| Add a sibling discount | Edit two `if/elif` chains | Add one class and one dict entry |

The tests were written against the old behaviour first and passed before the refactoring
started. `FakeWriter` records the invoice text in memory, so the tests do not touch the
disk.

## Project scenarios

Three Gherkin scenarios for US04 (join the queue with a topic), including a refused case,
are in [`project-scenarios.md`](project-scenarios.md).
