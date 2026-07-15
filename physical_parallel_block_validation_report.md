# PhysicalParallelCouplingBlock Prototype Validation Report

## Scope

- Prototype-only validation of OCV-driven equalization behavior.
- No production integration.
- No modifications to run_simulation or Gate 3 to Gate 7 infrastructure.
- Cases: 5.0/5.0, 5.0/4.9, 5.0/4.5 with symmetric Rc.

## Comparison Table

| case | block_type | rest_entry_soc_a | rest_entry_soc_b | rest_entry_delta_terminal_v | rest_entry_delta_ocv_v | max_abs_ia_rest_a | integrated_abs_equalization_ah | equalization_observed | max_abs_vbus_residual_v | max_abs_kcl_residual_a |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| A | diagnostic | 19.833333 | 19.833333 | 0.000000 | nan | 0.000000 | 0.000000 | False | 0.000e+00 | 0.000e+00 |
| A | physical | 19.833333 | 19.833333 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | False | 0.000e+00 | 0.000e+00 |
| B | diagnostic | 21.333333 | 19.829932 | 0.000000 | nan | 0.000000 | 0.000000 | False | 0.000e+00 | 0.000e+00 |
| B | physical | 20.192117 | 19.974030 | -0.012021 | 0.001758 | 0.008791 | 0.001228 | True | 0.000e+00 | 0.000e+00 |
| C | diagnostic | 27.333333 | 19.814815 | 0.000000 | nan | 0.000000 | 0.000000 | False | 0.000e+00 | 0.000e+00 |
| C | physical | 20.974322 | 19.843346 | -0.068148 | 0.009151 | 0.045756 | 0.006352 | True | 0.000e+00 | 0.000e+00 |

## Verdict

- OCV-driven equalization behavior is observable in prototype and stronger than diagnostic baseline in mismatch cases.
- mismatch_peak_rest_current_diagnostic_a: 0.000000
- mismatch_peak_rest_current_physical_a: 0.045756

## Reviewer-Safe Interpretation

- This prototype result is feasibility evidence only.
- It does not constitute physical validation of a final model.
- Near-zero residuals indicate algebraic consistency of each prototype solver, not real-world correctness.

- summary_csv: scripts/output/physical_parallel_block_validation_20260713_185856/physical_parallel_block_validation_summary.csv
