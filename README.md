# qa-perf-budget

Enforces wall-clock, allocation (tracemalloc peak), and peak-RSS budgets as assertions inside pytest. A Python package for property testing, fuzzing, and load simulation that runs locally, with a test suite designed to pass completely offline.

## Problem

Performance regressions slip past functional tests. Budget assertions turn limits into failures at the exact test that blew them.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Run the demo budget check:

```bash
qa-perf-budget --max-ms 100 --json
```

3. Python API:

```bash
python3 -c "from qa_perf_budget import assert_fast; print(assert_fast(lambda: 42, max_ms=1000))"
```

## Architecture

Budgets measure with `perf_counter` and `tracemalloc` peak; RSS comes from `resource.getrusage`. Use as a callable wrapper, decorator, or context manager — violations raise `BudgetExceeded` (an AssertionError).

## Usage

```python
from qa_perf_budget import PerfBudget

budget = PerfBudget(max_ms=50)
budget.measure(expensive_call)
```

CLI flags: `--max-ms`, `--work`, and `--json`. Exit `1` when the budget is exceeded.

## License

Apache-2.0. See [LICENSE](LICENSE).
