"""Algorithms for the Lecture 1 mini project.

Convention used for counting (the same one used in the lecture slides):

* a *comparison* is one evaluation of ``A[i] > key`` (line 5 of the pseudocode);
* a *shift* is one execution of ``A[i+1] = A[i]`` (line 6 of the pseudocode).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, MutableSequence, Sequence, Tuple


@dataclass(frozen=True)
class OpCount:
    """Number of comparisons and shifts performed by one insertion-sort run."""

    comparisons: int
    shifts: int


@dataclass(frozen=True)
class PassRecord:
    """State of the array after one pass of the outer loop."""

    j: int  # pass number as in the pseudocode (j = 2 .. n)
    key: object  # the element that was inserted in this pass
    array: Tuple  # snapshot of the whole array after the pass
    comparisons: int  # comparisons made in this pass only
    shifts: int  # shifts made in this pass only


# --------------------------------------------------------------------------- #
# Insertion sort
# --------------------------------------------------------------------------- #
def insertion_sort(a: MutableSequence) -> MutableSequence:
    """Sort ``a`` in place (fast version used for timing) and return it."""
    for j in range(1, len(a)):
        key = a[j]
        i = j - 1
        while i >= 0 and a[i] > key:
            a[i + 1] = a[i]
            i -= 1
        a[i + 1] = key
    return a


def insertion_sort_counted(a: MutableSequence) -> OpCount:
    """Sort ``a`` in place and return how many comparisons / shifts were made."""
    comparisons = 0
    shifts = 0
    for j in range(1, len(a)):
        key = a[j]
        i = j - 1
        while i >= 0:
            comparisons += 1
            if a[i] > key:
                a[i + 1] = a[i]
                shifts += 1
                i -= 1
            else:
                break
        a[i + 1] = key
    return OpCount(comparisons, shifts)


def insertion_sort_trace(values: Sequence) -> List[PassRecord]:
    """Run insertion sort on a copy of ``values`` and record every pass."""
    a = list(values)
    records: List[PassRecord] = []
    for j in range(1, len(a)):
        key = a[j]
        i = j - 1
        comparisons = 0
        shifts = 0
        while i >= 0:
            comparisons += 1
            if a[i] > key:
                a[i + 1] = a[i]
                shifts += 1
                i -= 1
            else:
                break
        a[i + 1] = key
        records.append(PassRecord(j + 1, key, tuple(a), comparisons, shifts))
    return records


# --------------------------------------------------------------------------- #
# Merge sort (used for the comparison required by the project)
# --------------------------------------------------------------------------- #
def _merge(left: List, right: List) -> List:
    out: List = []
    i = j = 0
    while i < len(left) and j < len(right):
        if right[j] < left[i]:
            out.append(right[j])
            j += 1
        else:
            out.append(left[i])
            i += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def merge_sort(a: Sequence) -> List:
    """Return a new sorted list (top-down merge sort, stable)."""
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    return _merge(merge_sort(a[:mid]), merge_sort(a[mid:]))


def merge_sort_counted(a: Sequence) -> Tuple[List, int]:
    """Return ``(sorted_list, number_of_comparisons)``."""
    if len(a) <= 1:
        return list(a), 0
    mid = len(a) // 2
    left, cl = merge_sort_counted(a[:mid])
    right, cr = merge_sort_counted(a[mid:])
    out: List = []
    i = j = 0
    comparisons = cl + cr
    while i < len(left) and j < len(right):
        comparisons += 1
        if right[j] < left[i]:
            out.append(right[j])
            j += 1
        else:
            out.append(left[i])
            i += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out, comparisons
