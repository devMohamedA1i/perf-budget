import json
import time

import pytest

from qa_perf_budget import BudgetExceeded, PerfBudget, assert_fast
from qa_perf_budget.cli import main


def _busy():
    total = 0
    for i in range(1000):
        total += i
    return total


def test_within_and_over_budget():
    budget = PerfBudget(max_ms=100000)
    assert budget.measure(_busy) == _busy()
    assert budget.measurements["elapsed_ms"] >= 0
    with pytest.raises(BudgetExceeded):
        assert_fast(lambda: time.sleep(0.05), max_ms=1)


def test_decorator_and_context():
    @PerfBudget(max_ms=100000)
    def add(a, b):
        return a + b

    assert add(2, 3) == 5
    budget = PerfBudget(max_ms=100000)
    with budget.check():
        pass
    assert budget.measurements["elapsed_ms"] >= 0


def test_cli(capsys):
    assert main(["--max-ms", "100000", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["within_budget"] is True
