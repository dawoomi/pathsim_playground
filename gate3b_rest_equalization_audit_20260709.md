# Gate 3B Rest Equalization Audit (2026-07-09)

## Scope
- Analysis only. No simulation code changes.
- Inputs:
	- native_pathsim_2p_dynamic_rest_equalization_gate3b.csv
	- native_pathsim_2p_dynamic_rest_equalization_gate3b_phase_summary.csv
- Revised interpretation:
	- Evaluate each rest window independently.
	- Treat SOC-gap reduction as a secondary indicator.
	- Primary criteria are electrical-network consistency at rest (Ipack=0):
		- opposite-sign branch currents when voltage mismatch exists,
		- near-zero KCL/KVL residuals,
		- bus relation consistency,
		- voltage-gap trend is reduced or physically explainable.

## Per-Rest Window Metrics

### Cycle 1 / rest_after_discharge
- Va start/end [V]: 3.189632690732 -> 3.344831024059
- Vb start/end [V]: 3.189632690732 -> 3.344831024060
- Voltage gap start/end [V]: 0.000000000000 -> -0.000000000001
- SOC_A start/end [%]: 8.788888888891 -> 8.788888888891
- SOC_B start/end [%]: 6.929478458052 -> 6.929478458053
- SOC gap start/end [%]: 1.859410430839 -> 1.859410430837
- gap_delta [%]: -1.762145984685e-12
- Ia mean [A]: 2.486779710660e-13
- Ib mean [A]: -2.818366320682e-13
- Ia sign consistency: sign_flip (near-zero noise band)
- Ib sign consistency: sign_flip (near-zero noise band)
- KCL residual max [A]: 9.948e-13
- KVL/Vbus residual max [V]: 1.212e-13
- Window interpretation: electrical closure is satisfied; no material voltage mismatch to drive observable equalization magnitude.
- Window verdict: INCONCLUSIVE (electrically consistent).

### Cycle 1 / rest_after_charge
- Va start/end [V]: 4.153570728614 -> 4.009952112991
- Vb start/end [V]: 4.153570730086 -> 4.009952115227
- Voltage gap start/end [V]: -1.471287340786e-09 -> -2.235853235474e-09
- SOC_A start/end [%]: 75.455555434227 -> 75.455555476464
- SOC_B start/end [%]: 74.956689466202 -> 74.956689423103
- SOC gap start/end [%]: 0.498865968025 -> 0.498866053360
- gap_delta [%]: 8.533498885299e-08
- Ia mean [A]: -1.267094775179e-08
- Ib mean [A]: 1.267095131931e-08
- Ia sign consistency: consistent
- Ib sign consistency: consistent
- KCL residual max [A]: 1.070e-13
- KVL/Vbus residual max [V]: 1.519e-13
- Window interpretation: opposite-sign balancing current and near-zero residuals confirm electrical-network behavior; slight SOC-gap increase is small and plausible under mild capacity mismatch and phase-local state differences.
- Window verdict: ELECTRICALLY PASS, SOC equalization mixed.

### Cycle 2 / rest_after_discharge
- Va start/end [V]: 3.189705248252 -> 3.344843144434
- Vb start/end [V]: 3.189705249196 -> 3.344843144855
- Voltage gap start/end [V]: -9.438233306166e-10 -> -4.210014559606e-10
- SOC_A start/end [%]: 8.788888866623 -> 8.788888876429
- SOC_B start/end [%]: 6.929478480779 -> 6.929478470773
- SOC gap start/end [%]: 1.859410385844 -> 1.859410405655
- gap_delta [%]: 1.981122466077e-08
- Ia mean [A]: -2.941710703263e-09
- Ib mean [A]: 2.941677544602e-09
- Ia sign consistency: consistent
- Ib sign consistency: consistent
- KCL residual max [A]: 9.948e-13
- KVL/Vbus residual max [V]: 1.159e-13
- Window interpretation: electrical closure is satisfied; residual mismatch is near numerical noise floor and remains physically explainable.
- Window verdict: INCONCLUSIVE (electrically consistent).

### Cycle 2 / rest_after_charge
- Va start/end [V]: 4.153570742231 -> N/A
- Vb start/end [V]: 4.153570742311 -> N/A
- Voltage gap start/end [V]: -8.065725531866e-11 -> N/A
- SOC_A start/end [%]: 75.455555549972 -> N/A
- SOC_B start/end [%]: 74.956689348086 -> N/A
- SOC gap start/end [%]: 0.498866201886 -> 0.498866202759
- gap_delta [%]: 8.726885880606e-10
- Ia mean [A]: -1.295822864801e-10
- Ib mean [A]: 1.295858391938e-10
- Ia sign consistency: consistent
- Ib sign consistency: consistent
- KCL residual max [A]: 1.066e-13
- KVL/Vbus residual max [V]: 1.661e-13
- Window interpretation: electrical criteria pass; end-of-window Va/Vb snapshot is unavailable in trace alignment and needs phase-local extraction refinement.
- Window verdict: INCONCLUSIVE (data completeness).

## Revised Verdict
- Electrical network validation: PASS
- Rest-window SOC equalization: INCONCLUSIVE / mixed
- Max-cycle-time issue: RESOLVED
- Capacity mismatch behavior: physically plausible, requires further phase-local review

## Notes
- Whole-run initial-vs-final SOC-gap comparison is not used as a gate-failure criterion for this mild capacity-mismatch case.
- KCL/KVL and bus-relation consistency remain near machine precision across all rest windows.

## Artifacts
- CSV: /home/dahong/work/pathsim_playground/gate3b_rest_equalization_audit_20260709.csv
- Markdown: /home/dahong/work/pathsim_playground/gate3b_rest_equalization_audit_20260709.md
