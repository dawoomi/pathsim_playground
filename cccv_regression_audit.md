# CCCV Historical Regression Audit

## Scope and Method
- Compared only existing artifacts and git history.
- No simulation code changes were made.
- Primary artifact pair:
  - scripts/output/experiment_report_20260702_171025_run1/experiment_report.json
  - scripts/output/experiment_report_20260716_164054_run1/experiment_report.json

## 1) Side-by-side parameter answers

| Item | 2026-07-02 run (171025) | 2026-07-16 run (164054) | Evidence source |
|---|---:|---:|---|
| charge_voltage_target_v | 4.19 | 4.20 | experiment_report.json configuration |
| charge_voltage_limit_v | Not serialized in report. In pre-divergence code, no separate runtime field and no charge-side generic voltage-limit termination in _cycle_end_reason. | 4.20 default as explicit runtime field (SimulationConfig.charge_voltage_limit_v) and passed into _cycle_end_reason. | git show 03bd026 / 33d5cea / 31ff93a |
| cv_entry_v_per_cell | Not serialized in report. In code default path: cv_entry_v_per_cell = charge_voltage_target_v when omitted. Effective default 4.19 unless overridden. | Not serialized in report. Same default rule remains. Effective default 4.20 unless overridden. | git show 03bd026 and 31ff93a |
| cv_taper_current_threshold | 0.05 (fraction). With cell_a_capacity_ah=5.0, absolute threshold = 0.25 A. | 0.05 (fraction). With cell_a_capacity_ah=3.0, absolute threshold = 0.15 A. | experiment_report.json + _check_cv_termination rule |
| cv_safety_timeout_s | 43200 s | 43200 s | experiment_report.json configuration |
| Upper voltage cut-off [V] | 4.20 V reached in charge events; termination still reported as cv_taper_current in this artifact. | 4.20 V reached; termination reported as max_voltage_reached. | aging_summary.json cycle_rows + experiment_report.json termination_analysis |

Notes:
- The compared report JSON files do not persist every runtime control field.
- For missing fields, values are derived strictly from commit-time code and defaults, not from re-running simulations.

## 2) Observed behavior divergence
- 2026-07-02 artifact primary charge termination: cv_taper_current.
- 2026-07-16 artifact primary charge termination: max_voltage_reached.
- Both traces can hit ~4.20 V, but the winner reason changed from taper-centric to voltage-limit-centric behavior.

## 3) First commit where divergence occurred
- First divergence-introducing commit: 33d5cea (2026-07-16 13:59:53).
- Why this is the first:
  - Adds charge-side voltage-limit termination branch in _cycle_end_reason.
  - Wires charge_voltage_limit_v argument at call sites (using runtime_config.charge_voltage_target_v in that commit).
  - This introduces a new termination path that did not exist in pre-33d5cea code.

## 4) What 31ff93a changed after divergence already existed
- 31ff93a is a follow-up refinement, not the first divergence point.
- It separates charge_voltage_limit_v into an explicit config field (default 4.20), rather than coupling the limit argument to charge_voltage_target_v.
- It also normalizes reason prefixes (capacity_limit/time_limit/max_voltage_reached) and adds wrapper_error candidate gating.

## 5) Last known good vs current behavior
- Last known good CCCV behavior (from historical artifact):
  - scripts/output/experiment_report_20260702_171025_run1/experiment_report.json
  - Charge events terminate by cv_taper_current while reaching ~4.20 V.
- Current behavior (from compared newer artifact):
  - scripts/output/experiment_report_20260716_164054_run1/experiment_report.json
  - Charge events terminate by max_voltage_reached at 4.20 V before taper-based completion can win.

## Conclusion
- Regression pivot is commit 33d5cea.
- Commit 31ff93a adjusts and formalizes the new model but is not the first commit that introduced the behavior change.
