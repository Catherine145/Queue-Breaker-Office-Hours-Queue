# Lab 6 — Smells in `legacy_invoice.py`

## Smells before refactoring

| Smell | Where | Principle it breaks |
| --- | --- | --- |
| Long `if/elif` chain on `kind` | Loop body and after the loop | **OCP:** a new student type means editing `make_invoice` |
| Magic numbers `1200`, `2000`, `5000`, `0.5` | Loop body and service fee | Readability and change safety |
| One function calculates, formats, writes a file and prints | Whole `make_invoice` | **SRP:** four reasons to change in one function |
| File opened with `open()` / `close()` instead of a context manager | Last lines | Resource leak if writing fails; hard to test |
| Fee is calculated course by course | Loop body | Duplicated rule; only total hours matter, so the loop adds no value |

The last smell is the one the hints point at. It also hides the fact that the fee rules
are the same for every course.

## Characterization tests

`tests/test_invoice_characterization.py` was written before the refactoring and run
against the unchanged `legacy_invoice.py`:

| Kind | Hours | Expected total | How it is calculated |
| --- | ---: | ---: | --- |
| regular | 6 | 7200 | 6 × 1200 |
| scholarship | 6 | 3600 | 6 × 1200 × 0.5 |
| international | 6 | 17000 | 6 × 2000 + 5000 |

The tests pass on the old code and on the new code.

## Refactoring moves

1. Named the magic numbers: `FEE_PER_HOUR`, `INTERNATIONAL_RATE`, `SERVICE_FEE`.
2. Moved each fee rule into its own policy class with a `fee(hours)` method.
3. Replaced the `if/elif` chain with a `POLICIES` lookup.
4. Injected the writer (`writer=None`) so the test can pass `FakeWriter`.
5. Removed the `print` from the calculation. Showing the invoice is now the caller's job.
6. Added `SiblingPolicy` (25% off the regular fee) test-first. Only `invoice.py` and the
   policy dictionary changed; `make_invoice` stayed the same.

## Result

```text
python -m pytest -q --cov=registration --cov=invoice --cov-report=term-missing
11 passed
invoice.py   27 statements   0 missed   100%
registration.py   20 statements   0 missed   100%
```

Ruff: `All checks passed!`
