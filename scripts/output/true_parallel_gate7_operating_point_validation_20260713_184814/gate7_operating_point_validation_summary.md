# Gate 7 Operating-Point Dependence Validation

## Objective

- Determine whether weak/inconsistent rest equalization is better explained by operating-point dependence (high vs low SOC) or approximation limitation.
- Symmetric Rc only, short validation runs only.

## Matrix

- Regions: high_soc (first-rest target around 70-90%), low_soc (first-rest target around 20-30%).
- Cases: A 5.0/5.0, B 5.0/4.9, C 5.0/4.5.

## Measurements At First-Rest Entry

- SOC_A, SOC_B
- OCV_A, OCV_B, delta_OCV
- terminal_voltage_A, terminal_voltage_B, delta_terminal_voltage
- first-rest equalization metrics (max abs branch current, integrated abs equalization Ah)

## Results

| region | case | cap_a | cap_b | SOC_A | SOC_B | delta_OCV [V] | delta_terminal_voltage [V] | first_rest_max_abs_ia [A] | first_rest_integrated_abs_equalization_ah | eq_observed |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| high_soc | A | 5.00 | 5.00 | 78.833333 | 78.833333 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | False |
| high_soc | B | 5.00 | 4.90 | 79.166667 | 78.843537 | 0.003098 | 0.000000 | 0.000000 | 0.000000 | False |
| high_soc | C | 5.00 | 4.50 | 80.500000 | 78.888889 | 0.015190 | 0.000000 | 0.000000 | 0.000000 | False |
| low_soc | A | 5.00 | 5.00 | 19.833333 | 19.833333 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | False |
| low_soc | B | 5.00 | 4.90 | 21.333333 | 19.829932 | 0.012033 | 0.000000 | 0.000000 | 0.000000 | False |
| low_soc | C | 5.00 | 4.50 | 27.333333 | 19.814815 | 0.068977 | 0.000000 | 0.000000 | 0.000000 | False |

## Interpretation (Reviewer-Safe)

- operating_point_signal: no_clear_difference
- high_soc_mismatch_peak_eq_current_a: 0.000000
- low_soc_mismatch_peak_eq_current_a: 0.000000
- Near-zero algebraic residuals indicate equation consistency only, not physical validation.
- If delta_OCV is nonzero while delta_terminal_voltage is near zero at first-rest entry, that may be expected for bus-constrained terminal voltage and does not by itself prove/disprove physical equalization driving terms.

## Classification

- [Validated Fact] Gate 7 matrix executed with symmetric Rc and produced first-rest measurements for both operating regions.
- [Validated Fact] Residual checks remained near zero in produced diagnostics.
- [Plausible Hypothesis] Observed differences between high/low regions may indicate operating-point sensitivity in the current approximation.
- [Not Yet Validated] Whether observed trends represent true physical coupling rather than approximation artifacts.

## Aggregate

- number_of_runs: 6
- max_residual_observed: max_bus=0.000e+00 V, max_kcl=0.000e+00 A
- results_csv: scripts/output/true_parallel_gate7_operating_point_validation_20260713_184814/gate7_operating_point_validation_results.csv
