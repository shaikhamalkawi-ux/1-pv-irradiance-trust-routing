# Reproducibility and data access — v1.0.2

The original R10 mathematical benchmark and field-result counts are retained unmodified. R12 adds local XLSX import, a synthetic template, printable engineering report and stale-result invalidation; see ui_verification.json and xlsx_verification.json. No historical data were rerun.

## Fully public computational reproduction
The mathematical solver and independent rational enumeration / MILP benchmark can be reproduced without any research data. The original pseudo-random seed is 7541026. Run the commands in README. Golden vectors are original synthetic inputs; regenerated golden.json matched the archived bytes. Compare objective checks, endpoint categories, minimum swaps, and MILP differences; machine-dependent timing is intentionally not frozen as a benchmark claim. The four additional unit-labelled examples test portability, not real-world performance.

## Reproduce the criterion on new or authorised input
1. Acquire a measured covariate, matched A/B observations, and a fixed group label in accordance with the source's licence and owner approval.
2. Freeze and document all original quality screens, timestamps, unit conversions and normalisations before computing the frontier. Use the same paired observations; do not alter the contrasts during measurement-gate perturbation.
3. Construct a CSV with one row per matched candidate: measurement,contrast,group. Include records outside the nominal gate because they may become admissible. For studies with multiple pairs, construct one CSV per fixed paired comparison. Never pool AC and DC outputs without a justified common metric.
4. Set a scientifically justified positive half-open gate [L,U), error cap, swap budget, margin reserve, and common contrast units; pass those parameters to threshold_frontier.py. Use --full-curve if a complete integer frontier is required. Preserve local certificates, source version, preprocessing script and settings. For group-constrained cases keep group labels fixed.
5. Repeat for the specified gates, pair comparisons, two models, required margins and budgets if reproducing R10: gates [200,1300), [100,1300), [300,1300), [200,1200), [200,1400) W/m²; caps through 0.50; profile error levels 0,0.02,0.05,0.10,0.125,0.25,0.375,0.50; budgets floor(K times 0.01,0.05,0.10,0.25,1.00); reserve fractions 0 and 0.5; fixed global count versus fixed day counts. These are stress-test settings, not metrological specifications.

## Historical PV sources
The R10 study uses different sources for distinct questions. The owner-controlled Qatar OTF telemetry and event narratives (2020–2024) support the separate sensor/event audit; no file or owner event record is provided here. Australian DKASC measurements are subject to source terms and are not republished, nor is their restricted derived data. Investigators should obtain the appropriate release and permissions directly from the data owner. Other observational sources can be located using the original providers:
- Cabauw high-resolution radiation climatology: https://doi.org/10.5281/zenodo.7093164
- Desert Knowledge Australia Solar Centre: https://www.dkasolarcentre.com.au/download?location=alice-springs
- PKINN example data: https://doi.org/10.17632/ckbnb4vmv9.1
- Jakarta public workbook sources: https://doi.org/10.17632/jsdkx4v6vb.1 and https://doi.org/10.17632/sk24tnxkr8.1
- Public pyranometer calibration workbook data: https://doi.org/10.17632/8ptkfx254m.1

See the research manuscript for source roles and field screens; the synthetic software release does not distribute the private manuscript. Request the exact historical source manifest, matched-input preprocessing specification and owner permissions through the project team (author correspondence in the paper). The historical private archive has not been published, and this public package does not by itself reproduce every historic field result byte-for-byte. This is intentional to respect source rights. Do not attempt to reconstruct the original records from aggregate tables.

## Public non-disclosive evidence
results_summary.json contains only high-level verified counts and a synthetic verification summary. These are nested sensitivity scenarios, not independent samples or a probability of protection. The public software release is a software artifact only; it is neither the full historical dataset nor a substitute for independent field validation.
