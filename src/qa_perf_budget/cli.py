"""CLI for qa-perf-budget."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import BudgetExceeded, PerfBudget


def build_parser():
    p = argparse.ArgumentParser(
        prog="qa-perf-budget", description="Demo performance budget enforcement."
    )
    p.add_argument("--max-ms", type=float, default=100)
    p.add_argument("--work", type=int, default=20000, help="amount of demo work (sum loop size)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _work(n):
    total = 0
    for i in range(n):
        total += i * i
    return total


def main(argv=None):
    args = build_parser().parse_args(argv)
    budget = PerfBudget(max_ms=args.max_ms)
    try:
        result = budget.measure(_work, args.work)
        payload = {"result": result, "measurements": budget.measurements, "within_budget": True}
        print(
            json.dumps(payload, indent=2)
            if args.json
            else f"elapsed={budget.measurements['elapsed_ms']}ms"
        )
        return 0
    except BudgetExceeded as exc:
        print(
            json.dumps({"within_budget": False, "error": str(exc)})
            if args.json
            else f"budget exceeded: {exc}",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
