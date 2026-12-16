"""Performance budgets as assertions: wall-clock and allocation budgets."""

from __future__ import annotations

import time
import tracemalloc
from contextlib import contextmanager
from functools import wraps


class BudgetExceeded(AssertionError):
    pass


def _peak_rss_mb():
    try:
        import resource

        rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        # macOS reports bytes, Linux reports kilobytes
        import sys

        return rss_kb / (1024 * 1024) if sys.platform == "darwin" else rss_kb / 1024
    except Exception:
        return 0.0


class PerfBudget:
    def __init__(
        self,
        max_ms=None,
        max_new_allocations_mb=None,
        max_peak_rss_mb=None,
        clock=time.perf_counter,
    ):
        self.max_ms = max_ms
        self.max_new_allocations_mb = max_new_allocations_mb
        self.max_peak_rss_mb = max_peak_rss_mb
        self.clock = clock
        self.measurements = {}

    def measure(self, fn, *args, **kwargs):
        start = self.clock()
        tracemalloc.start()
        try:
            result = fn(*args, **kwargs)
        finally:
            _current, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
        elapsed_ms = (self.clock() - start) * 1000
        allocated_mb = peak / (1024 * 1024)
        measurements = {
            "elapsed_ms": round(elapsed_ms, 6),
            "allocated_mb": round(allocated_mb, 6),
            "peak_rss_mb": round(_peak_rss_mb(), 4),
        }
        failures = []
        if self.max_ms is not None and elapsed_ms > self.max_ms:
            failures.append(f"time {elapsed_ms:.2f}ms > budget {self.max_ms}ms")
        if self.max_new_allocations_mb is not None and allocated_mb > self.max_new_allocations_mb:
            failures.append(
                f"allocations {allocated_mb:.4f}MB > budget {self.max_new_allocations_mb}MB"
            )
        if self.max_peak_rss_mb is not None and _peak_rss_mb() > self.max_peak_rss_mb:
            failures.append(f"peak RSS {_peak_rss_mb():.1f}MB > budget {self.max_peak_rss_mb}MB")
        if failures:
            raise BudgetExceeded("; ".join(failures))
        self.measurements = measurements
        return result

    def __call__(self, fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            return self.measure(fn, *args, **kwargs)

        return wrapper

    @contextmanager
    def check(self):
        start = self.clock()
        yield self
        elapsed_ms = (self.clock() - start) * 1000
        self.measurements = {"elapsed_ms": round(elapsed_ms, 6)}
        if self.max_ms is not None and elapsed_ms > self.max_ms:
            raise BudgetExceeded(f"time {elapsed_ms:.2f}ms > budget {self.max_ms}ms")


def assert_fast(fn, max_ms, *args, **kwargs):
    return PerfBudget(max_ms=max_ms).measure(fn, *args, **kwargs)
