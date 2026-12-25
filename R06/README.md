# R06 – Availability-aware alert-budget certificate
Public generic method extension to [R05](../R05/README_R05.md). The R06 field study is under restricted author review; neither raw measurements, field event ledger, private results nor file identifiers are distributed here.
- `r06_core.py`: sharp lower/upper bounds, exact random no-hit probability, paired equal-budget counts; Python + numpy.
- `test_r06.py`: exhaustive enumeration including 385 configurations of availability margins and random no-hit probabilities, 87,380 ordered-set overlap checks and invalid inputs.
- `test_r06_app.js`: browser logic with synthetic example.
- [Calculator](../r06.html): client-only, no upload, no network data transfer. Enter counts on an aligned support. Unrankability and listed events are distinct, and a bound is not fault recall.
Run: `python test_r06.py`, `node test_r06_app.js` (copy the root r06.html into this directory, or use the included copy if running offline).
