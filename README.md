# Online Bookstore testing project

Requires Python 3.12. Run all commands from this directory.

    python -m pip install -r requirements.txt
    python -m pytest -v
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml

Reproduce the experiments:

    python mutation/run_mutation.py rerun     # 14 mutants, starter vs expanded suite
    python flaky_demo/run_demo.py             # order-dependent test, 10 runs before/after

| Path | Content |
|---|---|
| `bookstore/` | corrected application |
| `tests/` | starter and designed tests |
| `mutation/` | mutation runner and mutant definitions |
| `flaky_demo/` | isolated demonstration, not collected by the normal test run |
| `evidence/` | terminal outputs, coverage XML, mutation results and logs |

The tag `baseline` marks the original code; `tests-on-original` marks the new tests run against it.
