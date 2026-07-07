# 10-Cycle Smoke/Regression Validation

**Status: PASS**

- Verified `get_resistance()` KPI routing across simulation, reporting, audit, and plotting paths.
- Clarified audit baseline semantics by separating raw event-level measurements from first valid full-cycle KPI values.
- Implemented baseline mismatch detection with explicit warning output.
- Validated end-to-end reporting correctness.
- Physical interpretation of `get_resistance()` is still under investigation and must not yet be treated as a confirmed degradation-resistance metric.
