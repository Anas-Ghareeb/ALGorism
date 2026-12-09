"""Command line entry point for the Lecture 1 mini project.

Examples
--------
    python main.py demo                 # traces from the lecture + exercise
    python main.py trace 6 5 3 1 8 7    # trace your own array
    python main.py experiment --quick   # fast run (about 10 seconds)
    python main.py experiment           # full run, n = 100 .. 5000
    python main.py all                  # demo + full experiment
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Sequence

from insertion_analysis import insertion_sort_counted, insertion_sort_trace
from insertion_analysis.experiments import (
    DEFAULT_SIZES,
    QUICK_SIZES,
    count_experiment,
    fit_exponent,
    save_csv,
    scaling_check,
    series,
    time_experiment,
)


def _fmt(values: Sequence) -> str:
    return " ".join(str(v) for v in values)


def print_trace(values: Sequence[int]) -> None:
    print(f"Start          : {_fmt(values)}")
    records = insertion_sort_trace(values)
    for r in records:
        print(
            f"Pass j={r.j:<2} key={r.key!s:<3}: {_fmt(r.array)}"
            f"   (comparisons={r.comparisons}, shifts={r.shifts})"
        )
    total_c = sum(r.comparisons for r in records)
    total_s = sum(r.shifts for r in records)
    print(f"Total          : {total_c} comparisons, {total_s} shifts\n")


def cmd_demo(_args: argparse.Namespace) -> None:
    print("=== Worked example from the lecture: [7, 3, 9, 2, 5] ===")
    print_trace([7, 3, 9, 2, 5])
    print("=== Exercise from the lecture: [6, 5, 3, 1, 8, 7, 2, 4] ===")
    print_trace([6, 5, 3, 1, 8, 7, 2, 4])
    print("=== Numerical problem: counting the work ===")
    for arr in ([4, 3, 2, 1], [1, 2, 3, 4]):
        ops = insertion_sort_counted(list(arr))
        print(f"{arr}: {ops.comparisons} comparisons, {ops.shifts} shifts")
    print()


def cmd_trace(args: argparse.Namespace) -> None:
    print_trace(args.values)


def cmd_experiment(args: argparse.Namespace) -> None:
    out = Path(args.out)
    sizes = QUICK_SIZES if args.quick else DEFAULT_SIZES
    repeats = 2 if args.quick else 3
    print(f"Counting operations for n in {list(sizes)} ...")
    counts = count_experiment(sizes, trials=3 if args.quick else 5)
    print("Timing (this can take a minute for the full run) ...")
    times = time_experiment(sizes, repeats=repeats, progress=lambda m: print("  " + m))
    print("Scaling check ...")
    scaling = scaling_check(repeats=repeats)

    from insertion_analysis.report import write_report  # imported late: needs matplotlib

    save_csv(counts, out / "operation_counts.csv")
    save_csv(times, out / "timings.csv")
    report = write_report(out, counts, times, scaling)

    print("\nEmpirical growth exponents (log-log slope):")
    for kind in ("sorted", "random", "reverse"):
        ns, ts = series(times, "insertion", kind)
        print(f"  insertion / {kind:<8}: {fit_exponent(ns, ts):.2f}")
    ns, ts = series(times, "merge", "random")
    print(f"  merge     / random  : {fit_exponent(ns, ts):.2f}")
    print(f"\nTripling n from {scaling.n_small} to {scaling.n_large}: x{scaling.ratio:.1f} (theory x9)")
    print(f"\nDone. Charts, CSV files and REPORT.md are in: {out.resolve()}")
    print(f"Report: {report.resolve()}")


def cmd_all(args: argparse.Namespace) -> None:
    cmd_demo(args)
    cmd_experiment(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Empirical analysis of insertion sort (CS314 Lecture 1).")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("demo", help="print the traces and answers used in the lecture")
    p.set_defaults(func=cmd_demo)

    p = sub.add_parser("trace", help="trace insertion sort on your own integers")
    p.add_argument("values", nargs="+", type=int)
    p.set_defaults(func=cmd_trace)

    for name, func in (("experiment", cmd_experiment), ("all", cmd_all)):
        p = sub.add_parser(name, help="run the counting + timing experiments and build the report")
        p.add_argument("--quick", action="store_true", help="smaller sizes, finishes in seconds")
        p.add_argument("--out", default="results", help="output folder (default: results)")
        p.set_defaults(func=func)
    return parser


def main(argv: List[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
