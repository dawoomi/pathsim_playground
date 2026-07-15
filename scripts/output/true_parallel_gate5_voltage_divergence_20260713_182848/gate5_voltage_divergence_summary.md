# Gate 5 Voltage Divergence Summary

## Scope

- No new physical model implementation.
- No run_simulation charge/taper/rest control modification.
- No TrueParallelPackBlock equation change.
- 2 full cycles per case only.

## Experimental Matrix

- Cell A capacity fixed at 5.0Ah.
- Cell B capacity fixed at 5.0Ah.
- RcA == RcB (symmetric) fixed.
- Cases: A 95/95, B 95/90, C 95/80, D 95/60, E 80/60, F 60/40.

## Results Table

| case | init_soc_a | init_soc_b | initial_soc_gap | initial_voltage_gap | max_abs_vdiff_rest | max_abs_ia_rest | max_abs_ib_rest | rest_soc_gap_start | rest_soc_gap_end | rest_soc_gap_delta | integrated_abs_equalization_ah | max_abs_vbus_residual | max_abs_current_balance_residual | max_abs_equalization_current | time_to_equalization_peak_s | equalization_observed | charge_by_max_time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| A | 95.00 | 95.00 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000e+00 | 0.000e+00 | 0 | 0 | False | False |
| B | 95.00 | 90.00 | 5 | 0.0268966 | 0.00071296 | 0.0035648 | 0.0035648 | -0.0510582 | -0.153138 | -0.102079 | 0.000406808 | 0.000e+00 | 0.000e+00 | 0.0035648 | 0 | True | False |
| C | 95.00 | 80.00 | 15 | 0.0814729 | 0.00238094 | 0.0119047 | 0.0119047 | -0.116617 | -0.459386 | -0.342768 | 0.00135841 | 0.000e+00 | 0.000e+00 | 0.0119047 | 0 | True | False |
| D | 95.00 | 60.00 | 35 | 0.282976 | 0.00902466 | 0.0451233 | 0.0451233 | 0.239012 | -1.07155 | -1.31056 | 0.00514587 | 0.000e+00 | 0.000e+00 | 0.0451233 | 0 | True | False |
| E | 80.00 | 60.00 | 20 | 0.201503 | 0.00783652 | 0.0391826 | 0.0391826 | 0.528413 | -0.612092 | -1.1405 | 0.0044652 | 0.000e+00 | 0.000e+00 | 0.0391826 | 0 | True | False |
| F | 60.00 | 40.00 | 20 | 0.17357 | 0.0288402 | 0.144201 | 0.144201 | 3.4135 | -0.610135 | -4.02364 | 0.0164676 | 0.000e+00 | 0.000e+00 | 0.144201 | 0 | True | False |

## Engineering Questions

Q1. Does symmetric-Rc rest equalization appear when only SOC differs? YES.
Q2. Does larger SOC mismatch increase equalization current? NO or inconsistent.
Q3. Does larger SOC mismatch increase rest SOC-gap reduction? NO or inconsistent.
Q4. Is observed behavior driven by voltage divergence, Rc asymmetry, both, or neither? voltage divergence or neither (Rc asymmetry not present in this matrix).
Q5. Based solely on Gate 3/4/5 evidence, should a new physical parallel-cell model be built? Current approximation shows at least partial voltage-divergence response under symmetric Rc. A new physical model is plausible but not strictly compelled by Gate 5 alone.

## Classification

- [Validated Fact] All Gate 5 cases were run with symmetric Rc and completed 2 full cycles without charge max-cycle-time termination.
- [Validated Fact] Algebraic residuals remained near zero across cases (KCL and Vbus constraints satisfied numerically).
- [Plausible Hypothesis] If symmetric-Rc cases still show limited rest equalization observability, replacement physical coupling is likely needed for validation goals.
- [Not Yet Validated] Physical realism of equalization magnitude and trajectory under real contact-path physics.

## Interpretation Rule Check

- Symmetric-Rc evidence is treated as primary for capacity- or voltage-driven equalization in this Gate 5 matrix.
- Any future asymmetric-Rc observability conclusions should be interpreted as perturbation diagnostics, not physical validation.

## Aggregate Console Stats

- number_of_cases_run: 6
- number_of_cases_completed_2_full_cycles: 6
- max_residual_observed: max_bus=0.000e+00 V, max_kcl=0.000e+00 A
- largest_rest_equalization_current_observed: 0.144201 A
- capacity_mismatch_only_equalization_validated: True
- gate5_voltage_divergence_results.csv: scripts/output/true_parallel_gate5_voltage_divergence_20260713_182848/gate5_voltage_divergence_results.csv
