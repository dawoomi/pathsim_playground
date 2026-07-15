# Gate 3 True Parallel Mild Mismatch Smoke Summary

## Scope and Interpretation

The Gate 3 PASS validates algebraic-block diagnostic behavior under an observable branch asymmetry. It does not prove that mild capacity mismatch alone produces physically meaningful rest equalization. In the symmetric-Rc case, Va and Vb can remain locked and rest current can remain zero. Therefore the asymmetric-Rc case is a diagnostic observability case, not final physical truth.

Sign convention remains: positive branch current means discharge current from cell into pack.

## Configuration

- Cell A capacity [Ah]: 5.0
- Cell B capacity [Ah]: 4.9
- Initial SOC A/B [%]: 95.0/95.0
- Full cycles requested: 2
- Pack current magnitude [A]: 2.0
- dt [s]: 30.0
- Max cycle time [s]: 20000.0
- SOC bounds [%]: 20.0 to 80.0
- RcA/RcB [Ohm]: 0.1/0.1
- Rest after discharge [s]: 600.0
- Rest after charge [s]: 600.0
- Charge target [V]: 4.15
- CV taper fraction: 0.05

## Artifacts

- gate3a_symmetric_cycle_summary.csv: scripts/output/true_parallel_gate3_mismatch_smoke_20260713_163918/gate3a_symmetric_cycle_summary.csv
- gate3a_symmetric_true_parallel_diagnostics.csv: scripts/output/true_parallel_gate3_mismatch_smoke_20260713_163918/gate3a_symmetric_true_parallel_diagnostics.csv
- gate3b_asymmetric_cycle_summary.csv: scripts/output/true_parallel_gate3_mismatch_smoke_20260713_163918/gate3b_asymmetric_cycle_summary.csv
- gate3b_asymmetric_true_parallel_diagnostics.csv: scripts/output/true_parallel_gate3_mismatch_smoke_20260713_163918/gate3b_asymmetric_true_parallel_diagnostics.csv

## Gate 3A (Symmetric Rc)

- RcA/RcB [Ohm]: 0.1/0.1
- Full cycles complete: YES (2/2)
- Rest equalization observable: NO
- SOC gap decreases during rest: NO
- Charge terminates normally (not max cycle time): YES
- Cell B lower-bound first: NO
- KCL residual check: PASS (max abs=0.000e+00 A)
- Vbus residual check: PASS (max abs=0.000e+00 V)
- Clamp/Warning events: 0/0
- Gate 3A status: OBSERVABILITY LIMITED / PASS (residual checks)

## Gate 3B (Small Asymmetric Rc)

- RcA/RcB [Ohm]: 0.1/0.11
- Full cycles complete: YES (2/2)
- Rest equalization observable: YES
- SOC gap decreases during rest: YES
- Charge terminates normally (not max cycle time): YES
- Cell B lower-bound first: NO
- KCL residual check: PASS (max abs=0.000e+00 A)
- Vbus residual check: PASS (max abs=8.882e-16 V)
- Clamp/Warning events: 0/0
- Gate 3B status: PASS

## Gate 3B Pass Criteria

- 2 full cycles complete: PASS
- During rest, Ia/Ib nonzero opposite-sign when Va!=Vb: PASS
- SOC gap decreases during rest: PASS
- Ia + Ib ~= Ipack: PASS (max abs KCL residual=0.000e+00 A)
- Va - Ia*RcA ~= Vbus: PASS
- Vb - Ib*RcB ~= Vbus: PASS
- Charge not terminated by max cycle time: PASS
- No clamp/warning events: PASS

Overall: PASS for diagnostic harness, NOT YET VALIDATED for physical capacity-mismatch-only equalization.

## Numeric Sanity Check

All values below are computed from the generated diagnostics CSV files.

### Gate 3A (Symmetric Rc)

- max_abs_vdiff_rest [V]: 0.000000000000
- max_abs_ia_rest [A]: 0.000000000000
- max_abs_ib_rest [A]: 0.000000000000
- rest_soc_gap_start [%]: 1.503401360544
- rest_soc_gap_end [%]: 1.500000000000
- rest_soc_gap_delta [%]: -0.003401360544
- integrated_abs_equalization_ah [Ah]: 0.000000000000
- max_abs_vbus_residual [V]: 0.000000000000
- max_abs_current_balance_residual [A]: 0.000000000000

Interpretation:
- Symmetric Rc case is observability-limited; Va and Vb can remain locked and rest current can remain zero.
- This is reported as not observable for rest equalization current, not as a model failure.

### Gate 3B (Small Asymmetric Rc)

- max_abs_vdiff_rest [V]: 0.009235254565
- max_abs_ia_rest [A]: 0.043977402693
- max_abs_ib_rest [A]: 0.043977402693
- rest_soc_gap_start [%]: 0.423912618730
- rest_soc_gap_end [%]: 0.656993697001
- rest_soc_gap_delta [%]: 0.233081078271
- integrated_abs_equalization_ah [Ah]: 0.199197455178
- max_abs_vbus_residual [V]: 0.000000000000888
- max_abs_current_balance_residual [A]: 0.000000000000

Interpretation:
- Gate 3B uses intentional Rc asymmetry for observability and is not final physical truth.
- Rc values here are not validated physical contact/path resistance values.
- If Gate 3B rest current is nonzero but appears unrealistically large, treat it as diagnostic-only behavior.

## Termination Reasons (Gate 3A)

- Cycle 1 (Discharge): Discharge end: at least one cell reached lower SOC bound (20.0%)
- Cycle 2 (Charge): Charge end: at least one cell reached upper SOC bound (80.0%)
- Cycle 3 (Discharge): Discharge end: at least one cell reached lower SOC bound (20.0%)
- Cycle 4 (Charge): Charge end: at least one cell reached upper SOC bound (80.0%)

## Termination Reasons (Gate 3B)

- Cycle 1 (Discharge): Discharge end: at least one cell reached lower SOC bound (20.0%)
- Cycle 2 (Charge): Charge end: at least one cell reached upper SOC bound (80.0%)
- Cycle 3 (Discharge): Discharge end: at least one cell reached lower SOC bound (20.0%)
- Cycle 4 (Charge): Charge end: at least one cell reached upper SOC bound (80.0%)
