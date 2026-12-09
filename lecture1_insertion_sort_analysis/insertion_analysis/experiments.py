"""Experiments: operation counts, running times, growth fitting, scaling."""
from __future__ import annotations

import csv
import gc
import math
import random
import statistics
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Sequence, Tuple

import numpy as np

from .algorithms import insertion_sort, insertion_sort_counted, merge_sort

KINDS: Tuple[str, ...] = ("sorted", "reverse", "random")
DEFAULT_SIZES: Tuple[int, ...] = (100, 250, 500, 1000, 2000, 3000, 4000, 5000)
QUICK_SIZES: Tuple[int, ...] = (100, 250, 500, 1000, 2000)


# --------------------------------------------------------------------------- #
# Input generation
# --------------------------------------------------------------------------- #
def make_input(kind: str, n: int, seed: int = 0) -> List[int]:
    """Create an input of ``n`` distinct integers of the requested kind."""
    if kind == "sorted":
        return list(range(n))
    if kind == "reverse":
        return list(range(n, 0, -1))
    if kind == "random":
        data = list(range(n))
        random.Random(seed).shuffle(data)
        return data
    raise ValueError(f"unknown input kind: {kind!r}")


# --------------------------------------------------------------------------- #
# Theory
# --------------------------------------------------------------------------- #
def theory_counts(kind: str, n: int) -> Tuple[float, float]:
    """Expected (comparisons, shifts) for distinct keys."""
    if kind == "sorted":
        return n - 1, 0
    if kind == "reverse":
        return n * (n - 1) / 2, n * (n - 1) / 2
    if kind == "random":  # average case: half of the inversions
        return n * (n - 1) / 4 + (n - 1) - _harmonic_term(n), n * (n - 1) / 4
    raise ValueError(kind)


def _harmonic_term(n: int) -> float:
    # Expected number of passes that stop at the front of the array (no extra
    # comparison): sum_{k=1}^{n-1} 1/(k+1)  ->  H_n - 1.
    return sum(1.0 / (k + 1) for k in range(1, n))


# --------------------------------------------------------------------------- #
# Operation counts
# --------------------------------------------------------------------------- #
@dataclass
class CountRow:
    kind: str
    n: int
    comparisons: float
    shifts: float
    theory_comparisons: float
    theory_shifts: float


def count_experiment(sizes: Iterable[int], trials: int = 5) -> List[CountRow]:
    """Count comparisons and shifts (random input: average over ``trials``)."""
    rows: List[CountRow] = []
    for kind in KINDS:
        for n in sizes:
            runs = trials if kind == "random" else 1
            cmp_total = 0
            shift_total = 0
            for t in range(runs):
                data = make_input(kind, n, seed=t)
                ops = insertion_sort_counted(data)
                cmp_total += ops.comparisons
                shift_total += ops.shifts
            tc, ts = theory_counts(kind, n)
            rows.append(CountRow(kind, n, cmp_total / runs, shift_total / runs, tc, ts))
    return rows


# --------------------------------------------------------------------------- #
# Timing
# --------------------------------------------------------------------------- #
@dataclass
class TimeRow:
    algorithm: str
    kind: str
    n: int
    seconds: float


def measure(func: Callable[[List[int]], object], base: Sequence[int], repeats: int = 3) -> float:
    """Median time (seconds) to sort a fresh copy of ``base`` with ``func``.

    For tiny inputs several sorts are timed together and divided, so the clock
    resolution does not distort the result.
    """
    n = max(len(base), 1)
    number = max(1, 2000 // n)
    samples: List[float] = []
    gc_was_enabled = gc.isenabled()
    gc.disable()
    try:
        for _ in range(repeats):
            copies = [list(base) for _ in range(number)]
            start = time.perf_counter()
            for c in copies:
                func(c)
            samples.append((time.perf_counter() - start) / number)
    finally:
        if gc_was_enabled:
            gc.enable()
    return statistics.median(samples)


ALGORITHMS: Dict[str, Callable[[List[int]], object]] = {
    "insertion": insertion_sort,
    "merge": merge_sort,
}


def time_experiment(
    sizes: Iterable[int],
    repeats: int = 3,
    progress: Callable[[str], None] = lambda _msg: None,
) -> List[TimeRow]:
    rows: List[TimeRow] = []
    for n in sizes:
        for kind in KINDS:
            base = make_input(kind, n, seed=1)
            for name, func in ALGORITHMS.items():
                seconds = measure(func, base, repeats)
                rows.append(TimeRow(name, kind, n, seconds))
                progress(f"n={n:<5} {name:<9} {kind:<8} {seconds * 1000:10.3f} ms")
    return rows


def series(rows: Iterable[TimeRow], algorithm: str, kind: str) -> Tuple[List[int], List[float]]:
    pts = sorted((r.n, r.seconds) for r in rows if r.algorithm == algorithm and r.kind == kind)
    return [p[0] for p in pts], [p[1] for p in pts]


# --------------------------------------------------------------------------- #
# Fitting
# --------------------------------------------------------------------------- #
def fit_exponent(ns: Sequence[float], ts: Sequence[float]) -> float:
    """Slope of log(t) against log(n): the empirical growth exponent."""
    slope, _ = np.polyfit(np.log(ns), np.log(ts), 1)
    return float(slope)


def fit_constant(ns: Sequence[float], ts: Sequence[float], f: Callable[[float], float]) -> float:
    """Least-squares constant c for t ~ c * f(n)."""
    fs = np.array([f(n) for n in ns], dtype=float)
    t = np.array(ts, dtype=float)
    return float((fs * t).sum() / (fs * fs).sum())


# --------------------------------------------------------------------------- #
# Scaling (numerical problem 3 of the lecture)
# --------------------------------------------------------------------------- #
def predict_time(t_known: float, n_known: int, n_new: int, power: float = 2.0) -> float:
    """Predict the running time for ``n_new`` from a known time at ``n_known``."""
    return t_known * (n_new / n_known) ** power


@dataclass
class ScalingResult:
    n_small: int
    n_large: int
    t_small: float
    t_large: float
    predicted_large: float

    @property
    def ratio(self) -> float:
        return self.t_large / self.t_small

    @property
    def predicted_ratio(self) -> float:
        return self.predicted_large / self.t_small


def scaling_check(n_small: int = 1000, factor: int = 3, repeats: int = 3) -> ScalingResult:
    """Check the O(n^2) prediction: tripling n should cost about 9x on reverse input."""
    n_large = n_small * factor
    t_small = measure(insertion_sort, make_input("reverse", n_small), repeats)
    t_large = measure(insertion_sort, make_input("reverse", n_large), repeats)
    return ScalingResult(n_small, n_large, t_small, t_large, predict_time(t_small, n_small, n_large))


# --------------------------------------------------------------------------- #
# Saving
# --------------------------------------------------------------------------- #
def save_csv(rows: Sequence[object], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(asdict(rows[0]).keys()))  # type: ignore[arg-type]
        writer.writeheader()
        for r in rows:
            writer.writerow(asdict(r))  # type: ignore[arg-type]
