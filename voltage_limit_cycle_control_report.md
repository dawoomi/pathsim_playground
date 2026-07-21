# Voltage-Limit-Aware Cycle Control Report

## Purpose
Implement voltage-limit-aware cycle termination in cycle control so charging does not continue under constant negative current after a cell reaches the configured max-voltage surface.

## Root Cause Summary From Voltage Debug Plot
- In the prior run, Cell A reached the PyBaMM max-voltage surface near 4.20 V.
- Charge current continued to be applied, so Va looked pinned while current remained negative.
- Sequence A network coupling was not the root cause; the issue was phase termination policy.

## Code Changes
File updated: simulation_engine.py

1. Added explicit voltage-limit config fields in SimulationConfig.
- charge_voltage_limit_v (default 4.20 V)
- discharge_voltage_limit_v (defaults to discharge_voltage_cutoff_v when not provided)

2. Updated _cycle_end_reason to return standardized reason categories.
- min_voltage_reached for discharge cutoff events
- max_voltage_reached for charge cutoff events
- capacity_limit for SOC-bound and CV-taper completion events

3. Updated CV termination reason prefixes.
- capacity_limit: cv_taper_current
- time_limit: cv_safety_timeout

4. Updated cycle loop arbitration in run_simulation.
- Uses charge_voltage_limit_v and discharge_voltage_limit_v in boundary checks
- Adds wrapper_error termination when Sequence A wrapper reports error
- Keeps time_limit for max cycle time fallback

5. Preserved Sequence A and wrapper contracts.
- No changes to Ia + Ib = Ipack, Vbus equations, or current-driven wrapper public APIs.

## Voltage Limit Settings
- charge_voltage_limit_v default: 4.20 V
- charge_voltage_target_v default: 4.15 V
- discharge_voltage_limit_v default: discharge_voltage_cutoff_v
- discharge_voltage_cutoff_v default: 2.50 V

## Termination Behavior Before vs After
Before:
- Charge could continue under negative current even when a cell was pinned near 4.20 V.
- Phase often ended later due to SOC/capacity criteria.

After:
- Charge phase now terminates with max_voltage_reached when any cell hits configured limit.
- Example validation case (target 4.25 V, limit 4.20 V):
  - stop_reason: max_voltage_reached: Charge end: at least one cell reached voltage limit (4.20 V, max=4.2000V)
  - steps: 44
  - final i_pack: -2.0 A at termination step (then phase exits)

## KCL/KVL Residual Summary
From updated cycle feasibility artifact cycle_feasibility_test_trace.csv:
- rows: 450
- max |KCL|: 2.220446049250313e-16 A
- max |KVL_A|: 8.881784197001252e-16 V
- max |KVL_B|: 8.881784197001252e-16 V
- wrapper errors: 0

Interpretation:
- Network coupling validity remains intact at machine precision during active solve.
- Policy-layer phase termination did not degrade algebraic consistency.

## Charge Plateau Check
Artifact used: voltage_limit_control_trace.csv with paired control cases.

Case A (target 4.15 V, limit 4.20 V):
- stops via capacity_limit: cv_taper_current
- plateau samples where v_max >= 4.199 V and i_pack < -0.05 A: 0

Case B (target 4.25 V, limit 4.20 V):
- stops via max_voltage_reached at 4.20 V
- plateau samples where v_max >= 4.199 V and i_pack < -0.05 A: 2
- With dt = 10 s, this corresponds to only transient edge samples, not a long pinned-charge plateau.

## PASS/FAIL Verdict
PASS

PASS criteria check:
1. PASS: CC charge no longer continues indefinitely after max-voltage event; phase ends via max_voltage_reached.
2. PASS: No long 4.20 V pinned plateau under continued negative current.
3. PASS: KCL/KVL residuals remain near machine precision.
4. PASS: No wrapper errors recorded in feasibility trace.
5. PASS: Per-phase termination reasons now include explicit categories (time_limit, capacity_limit, max_voltage_reached, min_voltage_reached, wrapper_error).

## Limitations
- Termination is evaluated per timestep; one boundary step can still show charging current before the phase breaks.
- Charge can still end by capacity_limit (CV taper) when target voltage is below the max-voltage limit by design.
- This change is cycle-policy logic only; it does not alter PyBaMM event surfaces or electrochemical internals.
