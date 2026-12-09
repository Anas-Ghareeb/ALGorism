"""Charts and the auto-generated REPORT.md for the Lecture 1 mini project."""
from __future__ import annotations

import datetime as _dt
import math
import platform
import sys
from pathlib import Path
from typing import List, Sequence

import matplotlib

matplotlib.use("Agg")  # no window needed: charts are saved as PNG files
import matplotlib.pyplot as plt
import numpy as np

from .experiments import (
    KINDS,
    CountRow,
    ScalingResult,
    TimeRow,
    fit_constant,
    fit_exponent,
    series,
)

COLORS = {"sorted": "#2ca02c", "reverse": "#d62728", "random": "#1f77b4"}
LABEL = {"sorted": "sorted (best)", "reverse": "reverse-sorted (worst)", "random": "random (average)"}


def _style(ax, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=9)


def plot_time_vs_n(rows: Sequence[TimeRow], path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    for kind in KINDS:
        ns, ts = series(rows, "insertion", kind)
        ax.plot(ns, [t * 1000 for t in ts], "o-", color=COLORS[kind], label=f"insertion, {LABEL[kind]}")
    ns, ts = series(rows, "merge", "random")
    ax.plot(ns, [t * 1000 for t in ts], "s--", color="black", label="merge sort, random")
    _style(ax, "Running time of insertion sort", "n (number of elements)", "time (ms)")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_theory_fit(rows: Sequence[TimeRow], path: Path) -> None:
    """Measured times against the fitted c*n (best) and c*n^2 (worst) curves."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    ns_f = np.linspace(min(r.n for r in rows), max(r.n for r in rows), 200)

    ns, ts = series(rows, "insertion", "sorted")
    c1 = fit_constant(ns, ts, lambda n: n)
    axes[0].plot(ns, [t * 1000 for t in ts], "o", color=COLORS["sorted"], label="measured (sorted input)")
    axes[0].plot(ns_f, c1 * ns_f * 1000, "-", color="black", label=f"fit: {c1 * 1e9:.1f} ns x n")
    _style(axes[0], "Best case follows O(n)", "n", "time (ms)")

    ns, ts = series(rows, "insertion", "reverse")
    c2 = fit_constant(ns, ts, lambda n: n * n)
    axes[1].plot(ns, [t * 1000 for t in ts], "o", color=COLORS["reverse"], label="measured (reverse input)")
    axes[1].plot(ns_f, c2 * ns_f**2 * 1000, "-", color="black", label=f"fit: {c2 * 1e9:.2f} ns x n^2")
    _style(axes[1], "Worst case follows O(n^2)", "n", "time (ms)")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_loglog(rows: Sequence[TimeRow], path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    for kind in KINDS:
        ns, ts = series(rows, "insertion", kind)
        k = fit_exponent(ns, ts)
        ax.loglog(ns, ts, "o-", color=COLORS[kind], label=f"insertion, {kind}  (slope {k:.2f})")
    ns, ts = series(rows, "merge", "random")
    k = fit_exponent(ns, ts)
    ax.loglog(ns, ts, "s--", color="black", label=f"merge sort, random  (slope {k:.2f})")
    _style(ax, "Log-log plot: the slope is the growth exponent", "n", "time (s)")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_operations(counts: Sequence[CountRow], path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    for kind in KINDS:
        pts = sorted((c.n, c.comparisons, c.theory_comparisons, c.shifts, c.theory_shifts) for c in counts if c.kind == kind)
        ns = [p[0] for p in pts]
        axes[0].plot(ns, [p[1] for p in pts], "o", color=COLORS[kind], label=f"{kind}: measured")
        axes[0].plot(ns, [p[2] for p in pts], "-", color=COLORS[kind], alpha=0.6, label=f"{kind}: theory")
        axes[1].plot(ns, [p[3] for p in pts], "o", color=COLORS[kind], label=f"{kind}: measured")
        axes[1].plot(ns, [p[4] for p in pts], "-", color=COLORS[kind], alpha=0.6, label=f"{kind}: theory")
    _style(axes[0], "Comparisons: measured vs formula", "n", "comparisons")
    _style(axes[1], "Shifts: measured vs formula", "n", "shifts")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_vs_merge(rows: Sequence[TimeRow], path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    for algo, style in (("insertion", "o-"), ("merge", "s-")):
        ns, ts = series(rows, algo, "random")
        ax.semilogy(ns, [t * 1000 for t in ts], style, label=f"{algo} sort, random input")
    ns, ts = series(rows, "insertion", "sorted")
    ax.semilogy(ns, [t * 1000 for t in ts], "^--", color=COLORS["sorted"], label="insertion sort, sorted input")
    _style(ax, "Insertion sort vs merge sort", "n", "time (ms, log scale)")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# --------------------------------------------------------------------------- #
def _pick(sizes: Sequence[int]) -> List[int]:
    s = sorted(set(sizes))
    return sorted({s[0], s[len(s) // 2], s[-1]})


def write_report(
    out_dir: Path,
    counts: Sequence[CountRow],
    times: Sequence[TimeRow],
    scaling: ScalingResult,
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    plot_time_vs_n(times, out_dir / "time_vs_n.png")
    plot_theory_fit(times, out_dir / "theory_fit.png")
    plot_loglog(times, out_dir / "loglog.png")
    plot_operations(counts, out_dir / "operations.png")
    plot_vs_merge(times, out_dir / "insertion_vs_merge.png")

    sizes = sorted({r.n for r in times})
    picked = _pick(sizes)
    exps = {}
    for kind in KINDS:
        ns, ts = series(times, "insertion", kind)
        exps[kind] = fit_exponent(ns, ts)
    ns, ts = series(times, "merge", "random")
    merge_exp = fit_exponent(ns, ts)
    n_max = sizes[-1]
    t_ins_rand = dict(zip(*series(times, "insertion", "random")))[n_max]
    t_ins_rev = dict(zip(*series(times, "insertion", "reverse")))[n_max]
    t_ins_sorted = dict(zip(*series(times, "insertion", "sorted")))[n_max]
    t_merge = dict(zip(*series(times, "merge", "random")))[n_max]

    L: List[str] = []
    L.append("# Empirical Analysis of Insertion Sort")
    L.append("")
    L.append(
        f"*CS314 Analysis of Algorithms - Lecture 1 mini project. Generated on "
        f"{_dt.date.today().isoformat()} with Python {sys.version.split()[0]} on {platform.system()} "
        f"({platform.machine()}).*"
    )
    L.append("")
    L.append("## 1. Objective")
    L.append(
        "Check experimentally that insertion sort is **Omega(n)** in the best case and **O(n^2)** in the worst "
        "and average cases, and compare it with merge sort (**Theta(n log n)**)."
    )
    L.append("")
    L.append("## 2. Method")
    L.append(f"- Algorithm: insertion sort exactly as in the lecture pseudocode (comparison = test `A[i] > key`, shift = `A[i+1] = A[i]`).")
    L.append(f"- Inputs: **sorted** (best case), **reverse-sorted** (worst case) and **random permutations** (average case, counts averaged over 5 seeds).")
    L.append(f"- Sizes: n = {', '.join(str(s) for s in sizes)}.")
    L.append("- Timing: `time.perf_counter`, median of several repetitions, garbage collector disabled, a fresh copy of the input for every run.")
    L.append("- Growth exponent: slope of the least-squares line through log(time) against log(n).")
    L.append("")
    L.append("## 3. Operation counts (machine independent)")
    L.append("")
    L.append("| input | n | comparisons | formula | shifts | formula |")
    L.append("|---|---:|---:|---:|---:|---:|")
    for c in counts:
        if c.n in picked:
            L.append(
                f"| {c.kind} | {c.n} | {c.comparisons:,.0f} | {c.theory_comparisons:,.0f} | "
                f"{c.shifts:,.0f} | {c.theory_shifts:,.0f} |"
            )
    L.append("")
    L.append(
        "Formulas: sorted = n-1 comparisons and 0 shifts; reverse = n(n-1)/2 comparisons and shifts; "
        "random = about n(n-1)/4 shifts (half of all pairs are inversions)."
    )
    L.append("")
    L.append("![operations](operations.png)")
    L.append("")
    L.append("## 4. Running time")
    L.append("")
    L.append("| n | insertion sorted (ms) | insertion random (ms) | insertion reverse (ms) | merge random (ms) |")
    L.append("|---:|---:|---:|---:|---:|")
    tab = {(r.algorithm, r.kind, r.n): r.seconds for r in times}
    for n in sizes:
        L.append(
            f"| {n} | {tab[('insertion', 'sorted', n)] * 1000:.3f} | {tab[('insertion', 'random', n)] * 1000:.3f} | "
            f"{tab[('insertion', 'reverse', n)] * 1000:.3f} | {tab[('merge', 'random', n)] * 1000:.3f} |"
        )
    L.append("")
    L.append("| series | empirical exponent | theory |")
    L.append("|---|---:|---|")
    L.append(f"| insertion, sorted | {exps['sorted']:.2f} | 1 (linear) |")
    L.append(f"| insertion, random | {exps['random']:.2f} | 2 (quadratic) |")
    L.append(f"| insertion, reverse | {exps['reverse']:.2f} | 2 (quadratic) |")
    L.append(f"| merge sort, random | {merge_exp:.2f} | slightly above 1 (n log n) |")
    L.append("")
    L.append("![time](time_vs_n.png)")
    L.append("")
    L.append("![fit](theory_fit.png)")
    L.append("")
    L.append("![loglog](loglog.png)")
    L.append("")
    L.append("## 5. Scaling check (n = 1000 -> 3000)")
    L.append(
        f"Reverse-sorted input: T({scaling.n_small}) = {scaling.t_small * 1000:.2f} ms and "
        f"T({scaling.n_large}) = {scaling.t_large * 1000:.2f} ms. Tripling n gave a ratio of **{scaling.ratio:.1f}x** "
        f"(O(n^2) predicts 9x, i.e. {scaling.predicted_large * 1000:.2f} ms)."
    )
    L.append("")
    L.append("## 6. Comparison with merge sort")
    L.append(
        f"At n = {n_max} on random data insertion sort needs {t_ins_rand * 1000:.1f} ms against "
        f"{t_merge * 1000:.1f} ms for merge sort ({t_ins_rand / t_merge:.1f}x slower), and the gap widens with n. "
        f"On already sorted data insertion sort takes only {t_ins_sorted * 1000:.2f} ms, "
        f"{'faster than' if t_ins_sorted < t_merge else 'similar to'} merge sort, because it does just n-1 comparisons."
    )
    L.append("")
    L.append("![vs merge](insertion_vs_merge.png)")
    L.append("")
    L.append("## 7. Conclusion")
    exact = all(
        c.comparisons == c.theory_comparisons and c.shifts == c.theory_shifts for c in counts if c.kind != "random"
    )
    rand_dev = max(
        (max(abs(c.comparisons - c.theory_comparisons) / c.theory_comparisons,
             abs(c.shifts - c.theory_shifts) / c.theory_shifts) for c in counts if c.kind == "random"),
        default=0.0,
    )
    L.append(
        f"- Operation counts {'match the formulas exactly' if exact else 'are close to the formulas'} for sorted and reverse inputs; "
        f"on random inputs the largest deviation from the average-case formula is {rand_dev * 100:.1f}%.")
    L.append(
        f"- Measured growth: sorted input exponent {exps['sorted']:.2f} (linear), random {exps['random']:.2f} and reverse "
        f"{exps['reverse']:.2f} (quadratic). Merge sort grows with exponent {merge_exp:.2f}.")
    L.append(
        f"- The number of **shifts** drives the cost: it is 0 in the best case and about n^2/4 to n^2/2 otherwise.")
    L.append(
        "- Insertion sort is a good choice for small or nearly sorted inputs and needs only O(1) extra memory (in place), "
        "but it is impractical for large random inputs, where merge sort (O(n) extra memory) is much faster: a time-for-space trade-off.")
    L.append("")
    path = out_dir / "REPORT.md"
    path.write_text("\n".join(L), encoding="utf-8")
    return path
