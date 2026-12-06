# Static analysis and refactoring

Code and evidence for the pair-programming and static-analysis exercise: a small grades
kata, a legacy fees function, and the refactored version with characterization tests.

| File | What it is |
| --- | --- |
| [`grades.py`](grades.py), [`test_grades.py`](test_grades.py) | Kata code and tests |
| [`legacy_fees.py`](legacy_fees.py) | Original fees code, kept as the “before” version |
| [`fees.py`](fees.py), [`test_fees.py`](test_fees.py) | Refactored code and characterization tests |
| [`before.txt`](before.txt) | Ruff and Pylint output before refactoring |
| [`findings.md`](findings.md) | Findings table, extra smells and the hidden bug |
| [`after.md`](after.md) | Before/after table and pairing notes |

## Run

```powershell
cd course_labs/lab6_static_analysis
..\..\.venv\Scripts\python.exe -m pytest -q
..\..\.venv\Scripts\python.exe -m ruff check grades.py fees.py test_grades.py test_fees.py
..\..\.venv\Scripts\python.exe -m pylint fees.py
```

`ruff check legacy_fees.py` still reports the original 17 problems on purpose; that file is
the “before” version and must not be cleaned.

## Results

- 23 tests passing (11 grades + 12 fees).
- Ruff clean on the new files; 17 problems in `legacy_fees.py`.
- Pylint: 4.86/10 before, 8.48/10 after.
- Cyclomatic complexity of the main fee function: 9 → 1.
- The hidden `ProcessAll` bug is fixed and covered by a scholarship-first test.
