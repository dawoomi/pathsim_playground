# Gate N10.2: Research Voltage Ceiling 4.30V Cycle Feasibility Test

## Purpose
Verify that a research voltage ceiling can be raised from the default 4.20V Chen2020 setting to 4.30V using the existing PyBaMMCellModel parameter override path, while preserving Sequence A coupling and wrapper behavior.

## Prior Finding: 4.20V Ceiling Caused By PyBaMM DFN Maximum Voltage Event
The earlier plateau was traced to PyBaMM DFN event handling, not Sequence A network equations or wrapper clamping. The DFN model registers a terminating `Maximum voltage [V]` event driven by `Upper voltage cut-off [V]`.

## Research Voltage Profile Definition
- Default production profile: `Upper voltage cut-off [V] = 4.20V`.
- Research profile: `Upper voltage cut-off [V] = 4.30V`.
- The research profile reuses `PyBaMMCellModel(parameter_overrides={"Upper voltage cut-off [V]": 4.30})`.
- This is a bounded research ceiling for voltage-stress / aging exploration, not a production safety limit.

## Code Changes
- Added no production code changes; the test reuses the existing `parameter_overrides` path in `PyBaMMCellModel`.
- Added a focused test harness: [scripts/research_voltage_430_cycle_feasibility_test.py](scripts/research_voltage_430_cycle_feasibility_test.py).
- Generated trace: [research_voltage_430_cycle_trace.csv](research_voltage_430_cycle_trace.csv).
- Generated plot: [research_voltage_430_cycle_plots.png](research_voltage_430_cycle_plots.png).

## Test Setup
- Sequence A pack block with algebraic KCL/KVL solve.
- Cell wrapper: current-driven PyBaMMCellModel.
- Baseline case: default Chen2020, `Upper voltage cut-off [V] = 4.20`, `charge_voltage_limit_v = 4.20`.
- Research case: override `Upper voltage cut-off [V] = 4.30`, `charge_voltage_limit_v = 4.30`, `charge_voltage_target_v = 4.25`.
- Optional stress case: mixed discharge / rest / charge sequence using the research profile.

## Baseline 4.20V Result
- Termination reason: baseline_420 / charge: max_voltage_reached: Charge end: at least one cell reached voltage limit (4.20 V, max=4.2000V)
- Max cell voltage reached: 4.200000 V
- Wrapper errors: 0
- Expected behavior confirmed: the default profile still stops near the original 4.20V ceiling.

## Research 4.30V Result
- Termination reason: research_430 / charge: capacity_limit: Charge end: at least one cell reached upper SOC bound (100.0%)
- Max cell voltage reached: 4.255695 V
- Wrapper errors: 0
- The charge phase exceeded 4.20V without immediate termination at the old ceiling.

## KCL/KVL Residual Summary
- Baseline max |KCL|: 0.000e+00 A
- Baseline max |KVL_A|: 8.882e-16 V
- Baseline max |KVL_B|: 8.882e-16 V
- Research max |KCL|: 0.000e+00 A
- Research max |KVL_A|: 8.882e-16 V
- Research max |KVL_B|: 8.882e-16 V
- Stress max |KCL|: 0.000e+00 A
- Stress max |KVL_A|: 8.882e-16 V
- Stress max |KVL_B|: 8.882e-16 V
- Sequence A network residuals remain at machine precision.

## Wrapper Error Summary
- Baseline wrapper_err count: 0
- Research wrapper_err count: 0
- Stress wrapper_err count: 0
- No wrapper errors were observed in the research voltage override path.

## Charge Plateau Check
- Baseline case still shows termination near the old 4.20V ceiling.
- Research case exceeds 4.20V and does not freeze at the old ceiling.
- The research ceiling shifts the allowed terminal-voltage window to 4.30V for bounded testing.

## PASS / FAIL Verdict
PASS

## Limitations
This test validates whether the research-voltage parameter override enables limited over-voltage simulation up to 4.30V. This does not validate abuse behavior, 4.5V safety events, gas generation, swelling, thermal runaway, or production safety behavior. 4.30V is used only as a bounded research ceiling for voltage-stress / aging exploration.

## Recommended Next Step
Use the 4.30V research profile only in bounded research/stress experiments and keep the default 4.20V profile for production-oriented runs.

## Artifacts
- Trace: [research_voltage_430_cycle_trace.csv](research_voltage_430_cycle_trace.csv)
- Plot: [research_voltage_430_cycle_plots.png](research_voltage_430_cycle_plots.png)
- CSV source: /home/dahong/work/pathsim_playground/research_voltage_430_cycle_trace.csv
- Plot source: /home/dahong/work/pathsim_playground/research_voltage_430_cycle_plots.png
