import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from insertion_analysis import (  # noqa: E402
    insertion_sort,
    insertion_sort_counted,
    insertion_sort_trace,
    merge_sort,
    merge_sort_counted,
)
from insertion_analysis.experiments import make_input, predict_time, theory_counts  # noqa: E402


@pytest.mark.parametrize("data", [[], [1], [2, 1], [1, 2], [3, 3, 3], [5, 2, 8, 1, 9], [-3, 4, -1, 0]])
def test_sorts_small_cases(data):
    assert insertion_sort(list(data)) == sorted(data)
    assert merge_sort(data) == sorted(data)


def test_sorts_random_inputs_like_builtin():
    rng = random.Random(42)
    for _ in range(200):
        data = [rng.randint(-50, 50) for _ in range(rng.randint(0, 60))]
        assert insertion_sort(list(data)) == sorted(data)
        assert merge_sort(data) == sorted(data)
        assert merge_sort_counted(data)[0] == sorted(data)


def test_insertion_sort_is_stable():
    pairs = [(2, "a"), (1, "b"), (2, "c"), (1, "d")]

    class Key:
        def __init__(self, p):
            self.p = p

        def __gt__(self, other):
            return self.p[0] > other.p[0]

    result = insertion_sort([Key(p) for p in pairs])
    assert [k.p for k in result] == [(1, "b"), (1, "d"), (2, "a"), (2, "c")]


# --- numbers printed in the lecture (worked example, answer key) ------------- #
def test_lecture_worked_example_counts():
    ops = insertion_sort_counted([7, 3, 9, 2, 5])
    assert (ops.comparisons, ops.shifts) == (8, 6)


def test_lecture_trace_matches_slide_30():
    rec = insertion_sort_trace([7, 3, 9, 2, 5])
    assert [r.array for r in rec] == [
        (3, 7, 9, 2, 5),
        (3, 7, 9, 2, 5),
        (2, 3, 7, 9, 5),
        (2, 3, 5, 7, 9),
    ]
    assert [(r.comparisons, r.shifts) for r in rec] == [(1, 1), (1, 0), (3, 3), (3, 2)]


def test_numerical_problem_answers():
    reverse = insertion_sort_counted([4, 3, 2, 1])
    assert (reverse.comparisons, reverse.shifts) == (6, 6)
    best = insertion_sort_counted([1, 2, 3, 4])
    assert (best.comparisons, best.shifts) == (3, 0)
    assert predict_time(2.0, 1000, 3000) == pytest.approx(18.0)


def test_exercise_array_is_sorted_by_trace():
    rec = insertion_sort_trace([6, 5, 3, 1, 8, 7, 2, 4])
    assert rec[-1].array == (1, 2, 3, 4, 5, 6, 7, 8)
    assert len(rec) == 7


# --- theory -------------------------------------------------------------- #
@pytest.mark.parametrize("n", [1, 2, 10, 100, 500])
def test_best_and_worst_case_formulas(n):
    best = insertion_sort_counted(make_input("sorted", n))
    worst = insertion_sort_counted(make_input("reverse", n))
    assert (best.comparisons, best.shifts) == (max(n - 1, 0), 0)
    assert worst.comparisons == worst.shifts == n * (n - 1) // 2


def test_average_case_is_close_to_theory():
    n = 400
    runs = [insertion_sort_counted(make_input("random", n, seed=s)) for s in range(40)]
    avg_shifts = sum(r.shifts for r in runs) / len(runs)
    avg_cmp = sum(r.comparisons for r in runs) / len(runs)
    tc, ts = theory_counts("random", n)
    assert avg_shifts == pytest.approx(ts, rel=0.03)
    assert avg_cmp == pytest.approx(tc, rel=0.03)


def test_merge_sort_comparisons_are_n_log_n():
    import math

    n = 1024
    _, c = merge_sort_counted(make_input("random", n, seed=3))
    assert c <= n * math.log2(n)
    assert c >= 0.5 * n * math.log2(n)


def test_make_input_rejects_unknown_kind():
    with pytest.raises(ValueError):
        make_input("zigzag", 5)
