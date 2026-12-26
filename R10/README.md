# R10 — Exact robustness frontiers for threshold-based decisions

Generic implementation of the fixed-count, optionally fixed-group-count, at-most-swap-budget frontier for paired contrasts under the gate [L,U). All examples and benchmark vectors here are original synthetic data. No restricted observation, field-derived record, manuscript or private audit is distributed.

A swap removes one nominally admitted row and adds one nominally excluded row of the same fixed group. It changes two membership indicators. Let s be the sign of the nominal paired mean and tau the required oriented advantage, in the same units as the paired contrast. For each group, sort removable oriented values descending and addable values ascending. Pool the positive paired differences in descending order (preserving each group prefix). The minimum margin is the nominal oriented mean minus the sum of the largest B positive differences divided by K, minus tau. The first-loss radius is the infimum error with nonpositive margin, capped at a declared E: distinguish attained, open, and no loss through E (right-censored). Exactness is in real arithmetic; binary64 near a boundary/zero may require higher precision. Fixed groups constrain composition, not correlation or calibration.

## Run
Python 3, NumPy and SciPy:
```sh
python -m pip install numpy scipy
python benchmark.py --out ./qa --public ./generated
node test_browser.js golden.json
```
The benchmark independently enumerates rational physical intervals/quota-feasible sets and compares a binary MILP. Re-running it generates original synthetic golden cases and timing results, which vary by machine.

Browser calculator: https://shaikhamalkawi-ux.github.io/1-pv-irradiance-trust-routing/r10.html
Input GHI, paired contrast (percentage points for the interface), optional fixed group per row. Runs locally, no user-uploaded data sent to a server; exported certificates include local input row indices. Python expects a dimensionless contrast when interpreting its witness margin_pp (100 times the contrast). For direct comparison with JS, use the raw loss divided by K. A null radius means no loss through the cap, not infinite protection. This is a deterministic conditional audit, not an instrument calibration or statistical confidence procedure.

Original generic code and synthetic fixtures: CC0-1.0 (see repository license). Credit: Ghassan Malkawi and collaborators. R10 is a research version, not a claim of publication.
