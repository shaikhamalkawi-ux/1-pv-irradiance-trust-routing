# Exact Decision Robustness Radii under Measurement Uncertainty
R09 — generic implementation and synthetic benchmark, Ghassan Malkawi and collaborators.

Find the first declared relative reading-error magnitude at which an observed paired contrast no longer strictly exceeds a target. This is a gate membership certificate, not a calibrated instrument tolerance or statistical interval.

* `critical_radius.py`: Python/NumPy first-loss search for independent fixed-count, independent variable-count, and common-gain supports. Inputs: finite nonnegative readings, paired normalized power differences, gate 0 < lower < upper, cap between 0 and 1. The nominal support must be nonempty.
* Result: `radius=null` means protected through the cap, not an infinite tolerance; an unattained infimum is open. Witness fields describe a selected support, not an extremal mean bound. The mathematical event algorithm is exact over real arithmetic; implementation uses binary64 and direct witness rechecks.
* For a margin floor tau below the absolute nominal advantage, orient the differences by the nominal sign and call audit(g, s*d - tau, lower, upper, cap). For a floor at or above nominal advantage, the strict requirement fails at zero. The app implements the fractional nominal margin directly.
* `benchmark_radius.py`: independently enumerates small rational-input feasible supports and gain intervals, including endpoint status. Run `python benchmark_radius.py --out ./qa` (NumPy required). 480 original synthetic cases, 1,440 model checks.
* `synthetic_benchmark.jsonl`: 96 original synthetic golden cases; `synthetic_QA.json` contains the full benchmark summary. Run `node test_browser_r09.js ../docs/r09.html synthetic_benchmark.jsonl` to verify 288 browser-engine checks.
* [Local-input calculator — Ghassan Malkawi](https://shaikhamalkawi-ux.github.io/1-pv-irradiance-trust-routing/r09.html). Inputs remain in the browser; no dataset is transmitted.
* The repository contains only generic original code and synthetic cases. Restricted observational records, derived outputs and manuscript are not shared here. No field calibration or statistical superiority is claimed.

Original R09 generic code and synthetic cases: CC0 1.0 Universal (https://creativecommons.org/publicdomain/zero/1.0/). Earlier releases remain unchanged.
