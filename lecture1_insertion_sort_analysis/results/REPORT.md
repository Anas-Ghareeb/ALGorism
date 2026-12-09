# Empirical Analysis of Insertion Sort

*CS314 Analysis of Algorithms - Lecture 1 mini project. Generated on 2026-12-08 with Python 3.14.11 on Windows (AMD64).*

## 1. Objective
Check experimentally that insertion sort is **Omega(n)** in the best case and **O(n^2)** in the worst and average cases, and compare it with merge sort (**Theta(n log n)**).

## 2. Method
- Algorithm: insertion sort exactly as in the lecture pseudocode (comparison = test `A[i] > key`, shift = `A[i+1] = A[i]`).
- Inputs: **sorted** (best case), **reverse-sorted** (worst case) and **random permutations** (average case, counts averaged over 5 seeds).
- Sizes: n = 100, 250, 500, 1000, 2000, 3000, 4000, 5000.
- Timing: `time.perf_counter`, median of several repetitions, garbage collector disabled, a fresh copy of the input for every run.
- Growth exponent: slope of the least-squares line through log(time) against log(n).

## 3. Operation counts (machine independent)

| input | n | comparisons | formula | shifts | formula |
|---|---:|---:|---:|---:|---:|
| sorted | 100 | 99 | 99 | 0 | 0 |
| sorted | 2000 | 1,999 | 1,999 | 0 | 0 |
| sorted | 5000 | 4,999 | 4,999 | 0 | 0 |
| reverse | 100 | 4,950 | 4,950 | 4,950 | 4,950 |
| reverse | 2000 | 1,999,000 | 1,999,000 | 1,999,000 | 1,999,000 |
| reverse | 5000 | 12,497,500 | 12,497,500 | 12,497,500 | 12,497,500 |
| random | 100 | 2,533 | 2,570 | 2,437 | 2,475 |
| random | 2000 | 1,002,451 | 1,001,492 | 1,000,460 | 999,500 |
| random | 5000 | 6,259,104 | 6,253,741 | 6,254,114 | 6,248,750 |

Formulas: sorted = n-1 comparisons and 0 shifts; reverse = n(n-1)/2 comparisons and shifts; random = about n(n-1)/4 shifts (half of all pairs are inversions).

![operations](operations.png)

## 4. Running time

| n | insertion sorted (ms) | insertion random (ms) | insertion reverse (ms) | merge random (ms) |
|---:|---:|---:|---:|---:|
| 100 | 0.009 | 0.113 | 0.206 | 0.078 |
| 250 | 0.012 | 0.746 | 1.250 | 0.206 |
| 500 | 0.050 | 3.076 | 5.741 | 0.496 |
| 1000 | 0.104 | 11.363 | 23.565 | 1.038 |
| 2000 | 0.210 | 52.840 | 90.372 | 2.239 |
| 3000 | 0.259 | 104.226 | 228.661 | 3.946 |
| 4000 | 0.351 | 181.550 | 372.488 | 5.335 |
| 5000 | 0.514 | 285.727 | 564.753 | 6.508 |

| series | empirical exponent | theory |
|---|---:|---|
| insertion, sorted | 1.08 | 1 (linear) |
| insertion, random | 2.00 | 2 (quadratic) |
| insertion, reverse | 2.04 | 2 (quadratic) |
| merge sort, random | 1.15 | slightly above 1 (n log n) |

![time](time_vs_n.png)

![fit](theory_fit.png)

![loglog](loglog.png)

## 5. Scaling check (n = 1000 -> 3000)
Reverse-sorted input: T(1000) = 24.63 ms and T(3000) = 223.80 ms. Tripling n gave a ratio of **9.1x** (O(n^2) predicts 9x, i.e. 221.71 ms).

## 6. Comparison with merge sort
At n = 5000 on random data insertion sort needs 285.7 ms against 6.5 ms for merge sort (43.9x slower), and the gap widens with n. On already sorted data insertion sort takes only 0.51 ms, faster than merge sort, because it does just n-1 comparisons.

![vs merge](insertion_vs_merge.png)

## 7. Conclusion
- Operation counts match the formulas exactly for sorted and reverse inputs; on random inputs the largest deviation from the average-case formula is 2.0%.
- Measured growth: sorted input exponent 1.08 (linear), random 2.00 and reverse 2.04 (quadratic). Merge sort grows with exponent 1.15.
- The number of **shifts** drives the cost: it is 0 in the best case and about n^2/4 to n^2/2 otherwise.
- Insertion sort is a good choice for small or nearly sorted inputs and needs only O(1) extra memory (in place), but it is impractical for large random inputs, where merge sort (O(n) extra memory) is much faster: a time-for-space trade-off.
