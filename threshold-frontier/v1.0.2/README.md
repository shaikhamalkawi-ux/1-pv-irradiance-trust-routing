# Threshold Decision Robustness Frontier (TDRF), v1.0.2
**Domain-neutral research software** accompanying the R12 engineering revision of the R10 photovoltaic study. Original generic code, synthetic examples, a verified aggregate summary, and a documented route for authorised historical replication. The accompanying conference manuscript is not distributed here.

[Open the browser calculator](https://shaikhamalkawi-ux.github.io/1-pv-irradiance-trust-routing/frontier.html) · [PV-specific R10 companion](https://shaikhamalkawi-ux.github.io/1-pv-irradiance-trust-routing/r10.html) · [Citation metadata](CITATION.cff)

## Engineering mode (R12)
Use the editable table (1–200 rows), a CSV or Excel XLSX file (browser limit 20,000 candidate rows, file limit 10 MB), or Python CLI for full-size datasets. [Download the actual Excel template](docs/TDRF_Input_Template.xlsx); replace its synthetic entries, leave the machine-readable headers, and use **Data** sheet (otherwise the first sheet). Paste values rather than formulas; optional group labels are fixed, blank = all. Legacy XLS, macros, encrypted, malformed and oversized files are rejected. XLSX import works locally using a current browser with support for native deflate decompression; no third-party runtime, network, or telemetry. Review units and gate before computing after a file import.

Set the gate, relative error, maximum removal–addition swaps and required share of nominal advantage. Export either the JSON certificate or a human-readable, printable **engineering report (HTML → Print / Save PDF)**. The report records the assumptions, nominal contrast, both models, conditional margins, minimum swaps at the evaluated error and cap, endpoint category, and interpretation; it omits raw rows and witness indices. Editing input invalidates the displayed result and disables both exports until the next computation. The real Jakarta and Cocoa public-source case summaries are read-only; Alice Springs describes the workflow without redistributing restricted derived values. All presets and the template are synthetic. Mathematical core and archived experiment results are unchanged.

[R12 UI regression](ui_verification.json) · [XLSX reader checks](xlsx_verification.json). The supplied optional Playwright test exercises the browser interface; Node adapter checks the XLSX parser without requiring a browser. Neither is a new field experiment.

## What the software computes
For rows with nonnegative measurements m and paired contrasts d=A−B, admission is L ≤ m < U with 0 < L < U. A declared relative error e expands each measurement to [m(1−e),m(1+e)]. Each alternative admissible support retains the nominal count K, optionally every fixed group count, and changes at most B admissions via swaps (one removal plus one addition). For nominal direction s, required oriented margin tau, ordered positive within-group removal/addition gains g_j, the minimum margin is
`abs(nominal_mean) - sum(first B positive gains)/K - tau`.
The minimum swap budget for loss is the first prefix reaching nonpositive margin. The first-loss error is its infimum over e in [0,E], not a probability. A failing event has an attained endpoint; an open infimum requires a witness beyond it; a censored result is protected only through E.

This is the specific gate-constrained inverse certificate; exchange and sorting principles themselves are established. Group labels must be fixed before perturbation. It is exact in real arithmetic and uses binary64 in implementation. Near numerical thresholds, use higher precision and recheck the witness independently. No confidence statement, sensor calibration or physical-fault truth is implied. A zero nominal contrast gives no strict nominal advantage. A reserve of 100% already gives zero margin at nominal admission.

## Reuse in other fields
The four examples are fully synthetic:
- Manufacturing inspection: measured thickness; A−B score; fixed production line.
- Environmental monitoring: nonnegative measured concentration; A−B score; station.
- Laboratory quality control: instrument reading; paired quality score; batch. This is not a clinical decision tool.
- Photovoltaics: irradiance; paired normalized-output contrast; day.

You provide the physical unit and contrast unit independently, and the contrast is never implicitly multiplied by 100 in the general interface. A common multiplicative change of measurement and gate units preserves the relative-error certificate. A positive rescaling of contrasts and required margin preserves the sign-loss certificate. Do not mix incompatible units or use a gate that is not scientifically justified.

## Run locally
Requires Python 3, NumPy; SciPy only for the independent MILP benchmark. Node is optional for JavaScript tests.
```bash
python -m pip install -r requirements.txt
python threshold_frontier.py examples/manufacturing.csv --lower 10 --upper 65 --cap .5 --error .1 --budget 2 --reserve .5 --units "score points" --out certificate.json
python -m unittest discover -s tests -v
python benchmark.py --out qa --public generated
node test_browser.js golden.json
node tests/test_app.js docs/frontier.html
# Optional parser test dependencies only (not needed by the calculator):
npm install --no-save xml-js jszip
node tests/test_xlsx_node.cjs
# Optional actual browser regression (requires playwright and Chromium):
python tests/test_app_playwright.py docs/frontier.html
```
The CSV requires `measurement,contrast`, optionally `group`. Use `--full-curve` for every integer budget when K is large; otherwise 21 evenly spread integer budgets plus the requested integer budget are sampled. In the browser, files are read locally and the JSON includes local witness row indices; do not share exports if their underlying data are restricted.

Python:
```python
from threshold_frontier import read_csv, audit
r = audit(read_csv("examples/manufacturing.csv"), 10, 65,
          cap=.5, budget=2, reserve=.5, units="score points", error=.1)
print(r["models"][1]["certificate"])
```
JavaScript:
```javascript
const {frontierModel} = require("./frontier.js");
const f = frontierModel([[9.9,-5,"a"],[10,2,"a"],[12,3,"a"]],10,65,.5,true);
console.log(f.inverse(1,Math.abs(f.nominal)/2));
```
The Python historical core's `margin_pp` is 100 times its input-unit margin; the neutral wrapper reports `margin` in the original contrast units. The JavaScript result uses original input units. A budget above K is equivalent to K.

## Reproducibility and citation
- [Public aggregate summary](results_summary.json) records verified R10 counts. It contains no telemetry, row identifiers, restricted derived records, owner-controlled metadata, or per-case restricted witnesses.
- [Reproduction guide](REPRODUCIBILITY.md) distinguishes synthetic reproduction, public-source provenance, and authorised historical replication.
- [Benchmark verification](benchmark_verification.json) documents the R10 mathematical regression only; no large field experiment was re-run.
- Version-specific [CITATION.cff](CITATION.cff) provides software citation metadata. Cite the versioned GitHub source until a permanent archival DOI becomes available after conference acceptance.

License: CC0 1.0 Universal for the original generic software and synthetic fixtures only. No permissions or redistribution rights are granted for third-party data.
