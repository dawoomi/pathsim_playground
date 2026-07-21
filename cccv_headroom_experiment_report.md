# CCCV Headroom Experiment Report

## Purpose
Compare zero-headroom CCCV (target/limit/model-cutoff collapsed at 4.20V) against separated headroom CCCV to verify whether clean CV taper completion is restored without changing Sequence A coupling physics.

## Prior Root-Cause Summary
Recent behavior showed fragile charge completion when charge target, controller charge voltage limit, and PyBaMM upper voltage cutoff were all 4.20V. The likely issue was control/event surface collapse at one voltage boundary, not Sequence A network coupling.

## Case A Configuration (Baseline / Zero Headroom)
- charge_voltage_target_v = 4.20
- charge_voltage_limit_v = 4.20
- Upper voltage cut-off [V] = 4.20

## Case B Configuration (Separated Headroom)
- charge_voltage_target_v = 4.20
- charge_voltage_limit_v = 4.25
- Upper voltage cut-off [V] = 4.30

## Termination Reason Comparison
- Case A (charge events): max_voltage_reached=2
- Case B (charge events): cv_taper_current=2

## CV / Taper Behavior Comparison
- Case A taper evidence (current reduction after target): False
- Case B taper evidence (current reduction after target): True
- Case B cv_taper_current termination observed: True

## Final SOC Comparison
- Case A last charge end SOC(avg): 67.467%
- Case B last charge end SOC(avg): 99.134%
- Delta (B - A): 31.667%

## End Voltage Comparison
- Case A last charge end Vavg: 4.200000V
- Case B last charge end Vavg: 4.202635V
- Case A max cell voltage observed: 4.200000V
- Case B max cell voltage observed: 4.214145V

## Final / Minimum Average Charge Current Comparison
- Case A minimum charge I_avg_abs: 2.850000A
- Case B minimum charge I_avg_abs: 0.004293A

## KCL/KVL Residual Summary
- Case A max |KCL|: 0.000e+00 A
- Case A max |KVL_A|: 4.441e-16 V
- Case A max |KVL_B|: 4.441e-16 V
- Case B max |KCL|: 9.828e-11 A
- Case B max |KVL_A|: 7.724e-10 V
- Case B max |KVL_B|: 7.724e-10 V
- Residuals near machine precision in both cases: True

## Wrapper Error Summary
- Case A wrapper_err count: 0
- Case B wrapper_err count: 0
- Any wrapper error observed: False

## Key Questions
1. Case A still problematic (max_voltage_reached/cv_safety_timeout/inconsistent): True
2. Case B terminates by cv_taper_current: True
3. Case B shows real CV/taper region (non-CC rectangular segment): True
4. Case B SOC exceeds early-termination behavior of Case A: True
5. KCL/KVL residuals near machine precision: True
6. Wrapper errors present: False
7. Case B avoids 4.2000V hard-stop while bounded below 4.25/4.30: True

## PASS / FAIL Verdict
PASS

## Limitations
This is a short 2-full-cycle experiment intended for control-surface diagnosis. It does not validate lifetime aging, abuse behavior, thermal safety, or production charge policy qualification.

## Final Interpretation
The issue is not Sequence A coupling or PyBaMM wrapper integration. The issue is the zero-headroom CCCV configuration where charge target, controller voltage limit, and PyBaMM upper cutoff collapse to the same 4.20V surface.

## Artifacts
- Trace CSV: cccv_headroom_experiment_trace.csv
- Plot PNG: cccv_headroom_experiment_plots.png
