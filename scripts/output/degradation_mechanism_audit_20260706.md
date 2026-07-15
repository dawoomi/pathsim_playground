# Degradation Mechanism Audit Report

Date: 2026-07-06
Scope: Root-cause audit for near-zero LLI/LAM/SEI movement in accelerated 50-cycle DFN runs.
Constraint: No solver/control/physics modifications applied.

## Executive Conclusion

Primary root cause is configuration decoupling across cycle boundaries:

- Degradation options are enabled at run start, but lifecycle reinitialization rebuilds DFN without those options.
- As a result, degradation mechanisms show a first-cycle transient and then become effectively flat from cycle 2 onward.
- This explains why LLI/LAM/SEI remain near-zero despite apparent observability plumbing.

Secondary contributors:

- Even when enabled, baseline Chen2020 degradation parameters are very weak for 50 cycles unless accelerated.
- Some selected observables are not robust as sole aging KPIs (they can appear flat/noisy at boundary snapshots).

## Evidence Summary

### A) Active degradation configuration at experiment start

Configured in both 50-cycle scripts:

- SEI: (reaction limited, none)
- LAM: reaction-driven
- Overrides:
  - SEI kinetic rate constant [m.s-1] = 1e-10
  - Negative electrode reaction-driven LAM factor [m3.mol-1] = 1e-6
  - Positive electrode reaction-driven LAM factor [m3.mol-1] = 1e-6

Code references:

- scripts/run_full_cycle_aging_experiment_50cycles.py lines 167-175
- scripts/run_visible_aging_experiment_50cycles.py lines 154-163

Parameter key validity check (PyBaMM 26.5.0, Chen2020):

- All three override keys exist in parameter set.
- Baseline values: SEI k = 1e-12; LAM factors = 0.0 (both electrodes).
- Therefore overrides are effective and significantly larger than baseline.

### B) Lifecycle transition drops degradation options

Cycle loop invokes reinitialization each event boundary:

- simulation_engine.py lines 1623-1631 call reinitialize_from_final_solution().

But reinitialization rebuilds default DFN():

- pybamm_cell_model.py line 352 uses pybamm.lithium_ion.DFN() with no degradation options argument.
- Therefore option set from the experiment-specific reconfigure step is not preserved after boundary transitions.

This is the strongest explanatory mechanism for cycle-1-only degradation movement.

### C) Artifact behavior is consistent with decoupling

From 50-cycle visible-aging artifacts:

- scripts/output/visible_aging_experiment_20260701_131345_50cycles/trace_with_degradation.csv

Per-cycle end values:

- SEI loss (Cell A): cycle1 = 2.483571e-04 Ah, cycle2 = 0.0, cycle50 = 0.0
- LAM_neg (Cell A): cycle1 = 1.412038e-04 %, cycle2 ≈ 2.84e-14, cycle50 ≈ 2.84e-14
- LLI (Cell A): cycle1 = 3.340820e-03 %, cycle2 = 3.301864e-03 %, cycle50 = 3.301864e-03 %
  - delta(cycle2->cycle50) ≈ -4.49e-10
  - max abs per-cycle delta after cycle2 ≈ 1.01e-11

Interpretation:

- Non-zero first-cycle pulse followed by numerical flatline is not consistent with continuously active accelerated degradation over 50 cycles.
- It is consistent with mechanism option drop after first lifecycle rebuild.

### D) Protocol sensitivity notes

Two 50-cycle protocols were used:

1) Full-range protocol (0-100% SOC + voltage cutoffs + CV timeout)
- scripts/run_full_cycle_aging_experiment_50cycles.py lines 198-215

2) Visible protocol (10-90% SOC window)
- scripts/run_visible_aging_experiment_50cycles.py lines 186-200

Both show the same cycle-1 pulse then flatten pattern for LLI/LAM/SEI diagnostics, indicating protocol differences are not the dominant root cause here.

## Hypothesis-by-Hypothesis Determination

### 1) Mechanisms active but too weak

Status: Partially true, but not primary.

- Baseline Chen2020 is weak for short horizons.
- However, this run already uses accelerated overrides (SEI k: 1e-10 vs 1e-12 baseline; LAM factors from 0 to 1e-6), so purely "too weak" does not explain immediate post-cycle-1 collapse.

### 2) Mechanisms configured but not coupled

Status: True (primary).

- Degradation options are configured initially.
- Lifecycle reinitialization reconstructs DFN without carrying options, breaking continuity of degradation submodel configuration across cycles.

### 3) Chosen parameter set produces negligible degradation

Status: True as secondary baseline context.

- With default Chen2020 degradation-related parameters, movement is often negligible over modest cycle counts.
- In this run, accelerated overrides were applied; therefore baseline-parameter weakness alone is insufficient to explain cycle-2+ flatline.

### 4) Selected diagnostic variables are not appropriate observables

Status: Partially true.

- Current tracked variables are valid but incomplete as sole KPIs.
- Additional robust observables available in model namespace include:
  - Total capacity lost to side reactions [A.h]
  - Total lithium lost to side reactions [mol]
  - Loss of lithium to negative SEI [mol]
  - Electrode active material volume fraction and change rates
- Relying only on LLI/LAM/SEI-capacity-at-boundary can hide nuance and can appear near-zero/noisy when model options are not consistently active.

## Final Assessment

Near-zero LLI/LAM/SEI in the completed 50-cycle accelerated run is primarily explained by degradation option decoupling during cycle-boundary lifecycle reinitialization, not by solver issues.

Secondary factors are baseline parameter weakness and KPI selection breadth, but they are not the main driver of the observed cycle-1-only movement pattern.

## Referenced Artifacts

- scripts/output/full_cycle_aging_experiment_20260701_160255_50cycles/report.json
- scripts/output/full_cycle_aging_experiment_20260701_160255_50cycles/degradation_by_cycle.csv
- scripts/output/full_cycle_aging_experiment_20260701_160255_50cycles/trace_with_degradation.csv
- scripts/output/visible_aging_experiment_20260701_131345_50cycles/report.json
- scripts/output/visible_aging_experiment_20260701_131345_50cycles/degradation_by_cycle.csv
- scripts/output/visible_aging_experiment_20260701_131345_50cycles/trace_with_degradation.csv
