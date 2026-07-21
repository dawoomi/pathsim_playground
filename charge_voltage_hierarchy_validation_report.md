# Charge Voltage Hierarchy Validation Report

## Purpose
Validate target-based voltage hierarchy so charge target, controller voltage limit, and PyBaMM upper cutoff are not collapsed to the same default voltage surface.

## Root Cause Summary
The CCCV headroom experiment showed that collapsing target/limit/cutoff at 4.20V caused fragile charge termination (max_voltage_reached), while separated headroom restored cv_taper_current and higher charge-end SOC.

## New Voltage Hierarchy Definition
- Input: charge_voltage_target_v
- Derived charge_voltage_limit_v (if not explicit): round_up_to_0p01(target * 1.01)
- Derived PyBaMM Upper voltage cut-off [V] (if not explicit): target + 0.10
- Explicit overrides are preserved.

## Derived Value Table
| target [V] | derived limit [V] | derived cutoff [V] |
|---:|---:|---:|
| 4.20 | 4.25 | 4.30 |
| 4.35 | 4.40 | 4.45 |
| 4.50 | 4.55 | 4.60 |
| 4.53 | 4.58 | 4.63 |

## Override Behavior
- Explicit limit override test: target=4.20, explicit limit=4.22 -> effective limit=4.22 (preserved)
- Explicit upper cutoff override test: target=4.20, explicit cutoff=4.40 -> effective cutoff=4.40 (preserved)

## 2-Cycle Smoke Test (target=4.20, derived hierarchy)
- Effective charge_voltage_limit_v: 4.25
- Effective Upper voltage cut-off [V]: 4.30
- Charge termination reasons: {'cv_taper_current': 2}
- Final charge SOC(avg): 99.363%
- Final charge Vavg: 4.205259V
- Minimum charge I_avg_abs: 0.000788A

## Termination Reason Comparison
- Baseline collapsed (4.20/4.20/4.20): {'max_voltage_reached': 2}
- Derived hierarchy (4.20/4.25/4.30): {'cv_taper_current': 2}

## KCL/KVL and Wrapper Summary
- max |KCL|: 1.207e-10 A
- max |KVL_A|: 9.485e-10 V
- max |KVL_B|: 9.485e-10 V
- wrapper_err count: 0

## PASS / FAIL Verdict
PASS

## Limitations
This is a short smoke validation and does not qualify long-horizon aging, abuse safety, or thermal limits. Higher targets (e.g., 4.50/4.53) are validated here for hierarchy derivation logic, not electrochemical safety qualification.
