# Empirical Analysis of Insertion Sort
**CS314 Analysis of Algorithms - Lecture 1 mini project**

Implements insertion sort exactly as in the lecture, counts its comparisons and shifts, times it on
sorted / reverse-sorted / random inputs for n = 100 ... 5,000, fits the growth curve against
O(n) and O(n^2), and compares it with merge sort. Everything (tables, charts, report) is generated
by one command.

## Requirements
Python 3.9+ and the packages in `requirements.txt` (matplotlib, numpy, pytest).

## Run it
**Windows:** double-click `run.bat` (installs the packages, runs the tests, then the demo and the experiment).

**Or by hand** (any OS):
```
pip install -r requirements.txt
python -m pytest -q            # 21 tests
python main.py demo            # traces from the lecture + the numerical-problem answers
python main.py trace 6 5 3 1 8 7 2 4   # trace any array you like
python main.py experiment      # full run (~20 s), results go to ./results
python main.py experiment --quick      # smaller run (~5 s)
```

## What you get in `results/`
| file | content |
|---|---|
| `REPORT.md` | the auto-written report: method, tables, exponents, scaling check, conclusion |
| `time_vs_n.png` | running time of insertion sort (3 inputs) and merge sort |
| `theory_fit.png` | measured time against the fitted `c*n` (best) and `c*n^2` (worst) curves |
| `loglog.png` | log-log plot; the slope is the empirical growth exponent |
| `operations.png` | measured comparisons / shifts against the exact formulas |
| `insertion_vs_merge.png` | the comparison with merge sort |
| `operation_counts.csv`, `timings.csv` | raw data |

## How this maps to the assignment (slide 44)
1. **Implement** - `insertion_analysis/algorithms.py` (counts comparisons and shifts).
2. **Experiment** - `insertion_analysis/experiments.py` (n = 100 ... 5,000; sorted, reverse, random).
3. **Analyze** - `theory_fit.png` and `loglog.png`: curves against O(n) and O(n^2).
4. **Report** - `results/REPORT.md` (copy tables and charts into a one-page Word/PDF; add your own words).

## Important before you submit
The numbers in `results/` were produced on the machine that built this project. **Run it on your own computer**
(`run.bat`) so the report shows your hardware and your timings; the shape of the curves will be the same.

## Project layout
```
insertion_analysis/   algorithms.py  experiments.py  report.py
tests/                test_insertion_sort.py   (checks the numbers printed in the lecture slides too)
main.py               command line interface
```
