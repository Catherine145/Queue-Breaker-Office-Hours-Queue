# Week 5 — Static analysis findings

## Tool versions

- Python 3.13
- Ruff 0.17.6
- Pylint 3.3.9

The full terminal output is in [`before.txt`](before.txt).

## Findings table

| Rule | Count | Smell (lecture name) | Refactoring |
| --- | ---: | --- | --- |
| F401 | 2 | Dead code (unused imports) | Delete `os` and `math` |
| PLR2004 | 6 | Magic numbers | Replace with named constants and an enum |
| C901 | 1 | Long, complex function | Split the rules into small functions / a rate table |
| PLR0913 | 1 | Too many parameters | Group the data in a `Course` object and remove the unused year |
| PLR0917 | 1 | Too many positional arguments | Same as above; newer Ruff reports this separately |
| ARG001 | 1 | Unused parameter `y` | Delete it |
| B006 | 1 | Mutable default argument | Use `extras=()` |
| E711 / E712 | 2 | Comparisons to `None` / `True` | Use `is not None` and a truth check |
| F841 | 1 | Dead code (`tmp`) | Delete the assignment |
| N802 | 1 | Bad function name | Rename `ProcessAll` to `process_all` |

Ruff 0.17 reports **17** problems, not the 16 shown in the handout. The extra one is
`PLR0917` (too many positional arguments), a rule that was added after the handout was
written. I kept the real output instead of editing it to match the handout.

Pylint gave `legacy_fees.py` **4.86/10**.

## Smells the linter did not report

1. **Mysterious names.** `d`, `t`, `y`, `s`, `disc`, `c` and `x` do not say what they
   contain. A reader has to decode the comment above `calc` before changing anything.
2. **Mixed responsibilities.** `report` calculates, formats, prints and returns;
   `process_all` calculates and prints. Calculation cannot be reused without printing.
3. **Duplicated call logic.** `process_all` repeats the `calc(...)` call for type 1 and
   type 2 instead of using one lookup. A new student type means editing the loop again.
4. **Primitive obsession.** A course is a dictionary with a magic `"h"` key. Nothing
   stops a caller from passing `{"hours": 3}` or a negative number.

## The hidden bug in `ProcessAll`

```python
ProcessAll([
    {"name": "Student A", "type": 1, "courses": [{"h": 3}], "summer": False},
    {"name": "Student B", "type": 3, "courses": [{"h": 3}], "summer": False},
])
# Student A 1050
# Student B 1050
```

The loop only calls `calc` when `type` is 1 or 2. Student B is type 3 (scholarship), so `fee`
still holds Student A's value from the previous iteration and Student B is printed with **1050**
instead of 0. If a scholarship student is first in the list, `fee` was never assigned and
Python raises `UnboundLocalError`. Pylint shows this as `possibly-used-before-assignment`;
Ruff does not catch it.

The fix is to calculate a fee for every student type, including scholarship students
(rate 0). `test_scholarship_first_also_gets_a_fee` covers the crash case.
