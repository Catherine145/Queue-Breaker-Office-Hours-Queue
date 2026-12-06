# Definition of Done

A story is Done only when all of these are true. The list applies to every story, not
only to the stories selected for a Sprint.

## For every story

- [ ] The acceptance criteria in the story are met, including the error case.
- [ ] The code is merged to `main` through a pull request with at least one review.
- [ ] New behaviour has unit tests; the tests were written before the code where possible.
- [ ] `pytest` passes locally and in GitHub Actions.
- [ ] The queue-rule coverage does not fall below 90% (current: 95% for `queue_logic.py`).
- [ ] `ruff check web_app app_tests bdd_scenarios seed.py wsgi.py` is clean. The lab folders run
      their own Ruff config so the legacy “before” files keep their warnings.
- [ ] At least one Gherkin scenario describes the behaviour, or an existing scenario is
      updated.
- [ ] The README or the relevant `project_docs/` page is updated if the user-facing behaviour
      changed.
- [ ] The PO has seen the increment in the Sprint Review and accepted it.
- [ ] The Jira story is moved to Done and its tasks are closed.

## For a release

- [ ] All MVP stories are accepted.
- [ ] The full test suite and the BDD suite pass on a clean checkout.
- [ ] The Docker image builds and the app starts with `docker compose up`.
- [ ] The demo script has been rehearsed by every presenter.
- [ ] A git tag (`v1.0`) is created and the release notes list the story IDs.

## Definition of Ready

A story can enter a Sprint only when:

- [ ] It follows the `As a ... I want ... so that ...` format.
- [ ] It has at least one happy path and one refused/edge scenario.
- [ ] The team has estimated it in story points.
- [ ] The dependencies are known, and no external service is required for the demo.
- [ ] It is small enough for one Sprint (≤ 8 points).
