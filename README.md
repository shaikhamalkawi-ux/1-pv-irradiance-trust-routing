# Threshold Decision Robustness Frontier (TDRF) — v1.0.0

**Current version · R10 research software** — [Multi-domain calculator (Ghassan Malkawi)](https://shaikhamalkawi-ux.github.io/1-pv-irradiance-trust-routing/frontier.html) · [Versioned source and citation](threshold-frontier/v1.0.0/) · [Frozen source snapshot](https://github.com/shaikhamalkawi-ux/1-pv-irradiance-trust-routing/tree/f9e036dc8df9685a5525de028d9cc080478a5e53/threshold-frontier/v1.0.0/) · [PV companion R10](https://shaikhamalkawi-ux.github.io/1-pv-irradiance-trust-routing/r10.html).

Domain-neutral measured gate, paired contrast, fixed groups, error and swap budget. CSV interface with arbitrary units, four original synthetic use cases, local calculator and JSON export. [Aggregate results](threshold-frontier/v1.0.0/results_summary.json) · [Reproducibility and access](threshold-frontier/v1.0.0/REPRODUCIBILITY.md) · [Independent benchmark](threshold-frontier/v1.0.0/benchmark_verification.json) · [CITATION.cff](threshold-frontier/v1.0.0/CITATION.cff). No restricted raw or derived observations, no private manuscript; complete historical reproduction requires authorised source access.

**Download the exact public-only ZIP:** [TDRF v1.0.0 archive](https://github.com/shaikhamalkawi-ux/1-pv-irradiance-trust-routing/blob/bebfd145c3706ad6fb83fba13eaaccddb87f449a/threshold-frontier/releases/Threshold_Decision_Robustness_Frontier_v1.0.0.zip) (SHA-256 `4c01e978fae7e9e90fe63909ede80b765a0c3af0cfc03f51721b78921b78f51e`). Version DOI `10.5281/zenodo.25670493` is reserved in the Zenodo draft; it is not registered until publication. Until then, use the frozen GitHub source citation.

---

# PV sensor alerts | Equal-budget audit

**R07** · [Measurement-support decision audit (Ghassan Malkawi)](https://shaikhamalkawi-ux.github.io/1-pv-irradiance-trust-routing/r07.html) · [Generic code and synthetic tests](R07/). New fixed-cardinality support certificate, shared-gain sweep, joint candidate feasibility and equal-budget review comparison. No restricted records or private field results are published.

**R06** · [Availability-aware public calculator](https://shaikhamalkawi-ux.github.io/1-pv-irradiance-trust-routing/r06.html) · [Generic audit code and synthetic tests](R06/). Private field results are for author review pending data-owner clearance; no field records or private results are distributed.

**R05** · [Temporal and episode-continuity app](https://shaikhamalkawi-ux.github.io/1-pv-irradiance-trust-routing/r05.html) · [Reproducible audit](R05/) · Cabauw 2018/2019 and Tamanrasset/Gobabeb; 29 monthly files. Queue-continuity runs are not fault episodes.

**R04** · [Two-network app](https://shaikhamalkawi-ux.github.io/1-pv-irradiance-trust-routing/?v=R04) · [Independent BSRN validation and rounded-cut certificate](R04/) · Ten stations, 332 primary station-days, 2,894 scenarios.

**R03** · [Station and season explorer](https://shaikhamalkawi-ux.github.io/1-pv-irradiance-trust-routing/index.html?v=R03) · [Data, collector and experiments](R03/) · Run `python exact.py` inside R03 for 19,683 rational checks. Eight stations, 88 complete station-days. The NOAA experiment measures queue turnover without fault labels.

[Interactive calculator](https://shaikhamalkawi-ux.github.io/1-pv-irradiance-trust-routing/)

Python 3, no dependencies. Run python audit.py for the six AC5 Table VI operating points and numerical checks, python overlap.py for the displacement bounds, and python workload.py to write workload.csv across prevalence scenarios. Rates are conditional on the archived Qatar matched sample. Reanalysis only. No raw telemetry, named event logs or individual predictions are included. The earlier scope below describes the original project.

# PV Irradiance Trust Routing

Companion repository for the conference manuscript **Sensor-Specific Trust and Operating-Point Transfer in Redundant PV Irradiance Measurements**.

## Research question
Can the same irradiance-sensor trust formulation and operating threshold be applied across redundant radiometers and later periods, or should trust be routed by sensor/channel and evidence state?

## Current Qatar result
The Qatar study found large channel-specific differences in evidential discrimination and an explicit alert/recall trade-off for interval type-2 (IT2) lower-bound routing. The manuscript does **not** claim broad IT2 superiority, physical sensor-fault diagnosis, or metrological calibration.

## Independent public-data extension
A prespecified transfer test is being prepared with the **NREL Solar Radiation Research Laboratory (SRRL) Baseline Measurement System (BMS)**. SRRL provides one-minute irradiance data from redundant, traceably calibrated radiometers together with instrument histories, calibration information, maintenance records, and Data Quality Statements.

Primary public-data citation:

> Stoffel, T., & Andreas, A. *NREL Solar Radiation Research Laboratory (SRRL): Baseline Measurement System (BMS), Golden, Colorado*. NREL / NLR Data Catalog. DOI: 10.7799/1052221.

Candidate external pair: primary and secondary global-horizontal CMP22 pyranometers, subject to a frozen channel/history audit before analysis.

## Repository policy
- Qatar source telemetry and owner-event records are not redistributed.
- Public SRRL data are referenced from the authoritative MIDC/NLR source.
- Qatar fuzzy memberships and thresholds will **not** be copied as universal constants to SRRL; local fit/calibration/test periods are required.
- The external estimand is transfer of the **trust-routing principle**, not equality of Qatar and SRRL scores.

## Planned structure
- `src/` trust-feature and IT2/type-1 code
- `configs/` frozen rule/membership/threshold specifications
- `tests/` chronology, equation, and leakage checks
- `results/` public result tables
- `supplement/` conference supplementary material
- `external_data/` SRRL provenance and download records
- `restricted_data/` Qatar-data/event-registry boundary

## Historical status
Public research companion. Manuscript authorship/affiliations will be synchronized after collaborator confirmation.
