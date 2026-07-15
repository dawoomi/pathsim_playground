# Gate 4 Boundary Sweep Summary

## Scope

- Approximation boundary mapping for current TrueParallelPackBlock only.
- Short 2-cycle smoke runs only.

## Non-Goals

- No new physical parallel-cell model implementation.
- No run_simulation charge/taper/rest logic changes.
- No TrueParallelPackBlock physics changes.
- No aging runs and no long-cycle studies.

## Sweep Matrix

- Capacity mismatch sweep: 5.0/5.0, 5.0/4.99, 5.0/4.95, 5.0/4.90, 5.0/4.75, 5.0/4.50.
- Rc conditions: symmetric, small asymmetric, exaggerated asymmetric.

## Numeric Results Table

| case_id | capA | capB | rc_condition | RcA | RcB | cycles_done | max_abs_vdiff_rest | max_abs_ia_rest | max_abs_ib_rest | rest_soc_gap_start | rest_soc_gap_end | rest_soc_gap_delta | integrated_abs_equalization_ah | max_abs_vbus_residual | max_abs_current_balance_residual | eq_current_C_rate | eq_integrated_fraction | rest_blocks | nonzero_rest_blocks | charge_by_max_time |
|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 5.00 | 5.00 | symmetric | 0.100 | 0.100 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000e+00 | 0.000e+00 | 0 | 0 | 3 | 0 | False |
| 2 | 5.00 | 5.00 | small_asymmetric | 0.100 | 0.110 | 2 | 0.00911511 | 0.0434053 | 0.0434053 | -1.08011 | -0.849183 | 0.230929 | 0.0123449 | 8.882e-16 | 0.000e+00 | 0.00868106 | 0.00246897 | 3 | 3 | False |
| 3 | 5.00 | 5.00 | exaggerated_asymmetric | 0.100 | 0.200 | 2 | 0.104377 | 0.347922 | 0.347922 | -10.7883 | -7.83435 | 2.95394 | 0.101428 | 8.882e-16 | 0.000e+00 | 0.0695843 | 0.0202856 | 3 | 3 | False |
| 4 | 5.00 | 4.99 | symmetric | 0.100 | 0.100 | 2 | 0 | 0 | 0 | 0.150301 | 0.149967 | -0.000334001 | 0 | 0.000e+00 | 0.000e+00 | 0 | 0 | 3 | 0 | False |
| 5 | 5.00 | 4.99 | small_asymmetric | 0.100 | 0.110 | 2 | 0.00911511 | 0.0434053 | 0.0434053 | -0.931896 | -0.701069 | 0.230826 | 0.0123449 | 8.882e-16 | 0.000e+00 | 0.00868106 | 0.00246897 | 3 | 3 | False |
| 6 | 5.00 | 4.99 | exaggerated_asymmetric | 0.100 | 0.200 | 2 | 0.104377 | 0.347922 | 0.347922 | -10.6595 | -7.70159 | 2.9579 | 0.101428 | 8.882e-16 | 0.000e+00 | 0.0695843 | 0.0202856 | 3 | 3 | False |
| 7 | 5.00 | 4.95 | symmetric | 0.100 | 0.100 | 2 | 0 | 0 | 0 | 0.750842 | 0.749158 | -0.0016835 | 0 | 0.000e+00 | 0.000e+00 | 0 | 0 | 3 | 0 | False |
| 8 | 5.00 | 4.95 | small_asymmetric | 0.100 | 0.110 | 2 | 0.00911511 | 0.0434053 | 0.0434053 | -0.333042 | -0.10263 | 0.230412 | 0.0123449 | 8.882e-16 | 0.000e+00 | 0.00868106 | 0.00246897 | 3 | 3 | False |
| 9 | 5.00 | 4.95 | exaggerated_asymmetric | 0.100 | 0.200 | 2 | 0.104377 | 0.347922 | 0.347922 | -10.1391 | -7.16517 | 2.97391 | 0.101428 | 8.882e-16 | 0.000e+00 | 0.0695843 | 0.0202856 | 3 | 3 | False |
| 10 | 5.00 | 4.90 | symmetric | 0.100 | 0.100 | 2 | 0 | 0 | 0 | 1.5034 | 1.5 | -0.00340136 | 0 | 0.000e+00 | 0.000e+00 | 0 | 0 | 3 | 0 | False |
| 11 | 5.00 | 4.90 | small_asymmetric | 0.100 | 0.110 | 2 | 0.00923525 | 0.0439774 | 0.0439774 | 0.423913 | 0.656994 | 0.233081 | 0.0124611 | 8.882e-16 | 0.000e+00 | 0.00879548 | 0.00249222 | 3 | 3 | False |
| 12 | 5.00 | 4.90 | exaggerated_asymmetric | 0.100 | 0.200 | 2 | 0.104377 | 0.347922 | 0.347922 | -9.47661 | -6.48232 | 2.99429 | 0.101428 | 8.882e-16 | 0.000e+00 | 0.0695843 | 0.0202856 | 3 | 3 | False |
| 13 | 5.00 | 4.75 | symmetric | 0.100 | 0.100 | 2 | 0 | 0 | 0 | 3.75439 | 3.74561 | -0.00877193 | 0 | 0.000e+00 | 0.000e+00 | 0 | 0 | 3 | 0 | False |
| 14 | 5.00 | 4.75 | small_asymmetric | 0.100 | 0.110 | 2 | 0.0102992 | 0.0490439 | 0.0490439 | 2.67472 | 2.9321 | 0.257375 | 0.013394 | 8.882e-16 | 0.000e+00 | 0.00980877 | 0.00267879 | 3 | 3 | False |
| 15 | 5.00 | 4.75 | exaggerated_asymmetric | 0.100 | 0.200 | 2 | 0.104377 | 0.347922 | 0.347922 | -7.40553 | -4.34754 | 3.05799 | 0.101428 | 8.882e-16 | 0.000e+00 | 0.0695843 | 0.0202856 | 3 | 3 | False |
| 16 | 5.00 | 4.50 | symmetric | 0.100 | 0.100 | 2 | 0 | 0 | 0 | 7.51852 | 7.5 | -0.0185185 | 0 | 0.000e+00 | 0.000e+00 | 0 | 0 | 3 | 0 | False |
| 17 | 5.00 | 4.50 | small_asymmetric | 0.100 | 0.110 | 2 | 0.0115492 | 0.0549964 | 0.0549964 | 6.40111 | 6.69108 | 0.289969 | 0.0142861 | 8.882e-16 | 0.000e+00 | 0.0109993 | 0.00285722 | 3 | 3 | False |
| 18 | 5.00 | 4.50 | exaggerated_asymmetric | 0.100 | 0.200 | 2 | 0.104377 | 0.347922 | 0.347922 | -3.6469 | -0.473298 | 3.1736 | 0.101428 | 8.882e-16 | 0.000e+00 | 0.0695843 | 0.0202856 | 3 | 3 | False |

## Engineering Interpretation

- Residual metrics remain near zero across sweep in current runs, indicating algebraic consistency of this approximation implementation.
- Symmetric-Rc cases are primary evidence for capacity-mismatch-only equalization observability.
- Asymmetric-Rc cases are perturbation/observability cases and are not physical validation by themselves.
- If current magnitude appears physically suspicious while residuals are near zero, that indicates algebraic consistency does not imply physical correctness.

## Classification

Validated Fact:
- Sweep executed over requested capacity and Rc matrix with 2-cycle runs.
- Algebraic residuals are near zero in produced outputs.

Plausible Hypothesis:
- Observability of rest equalization in this approximation is strongly influenced by Rc asymmetry.

Not Yet Validated:
- Physical validity of observed equalization magnitudes and trend under mild mismatch alone.

## Recommendation

Use this boundary map as an evidence baseline for replacement-model decision. If symmetric-Rc mismatch-only cases continue to show limited or inconsistent rest equalization observability while asymmetric cases dominate observability, then moving to a more physical parallel-cell coupling model is justified for physical-validation goals.

Results CSV: scripts/output/true_parallel_gate4_boundary_sweep_20260713_181029/gate4_boundary_sweep_results.csv

## Console Summary

- number_of_cases_run: 18
- number_of_cases_completed_2_full_cycles: 18
- max_residual_observed: max_bus=8.882e-16 V, max_kcl=0.000e+00 A
- largest_rest_equalization_current_observed: 0.347922 A
- capacity_mismatch_only_equalization_validated: False
