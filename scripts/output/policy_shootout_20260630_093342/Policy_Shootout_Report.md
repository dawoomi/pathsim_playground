# Policy Shootout Report

Scenario: identical CV charging run with Stage 3 policy swap only.

## Summary Table

| Policy | CV Entry Time (s) | CV Duration (s) | Termination Reason | Final SOC (%) | Final Current Pack (A) | Voltage Std (V) | Oscillation Ratio | Gap to Taper (cell A, A) |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| linear_cccv | 5854.0 | 1800.0 | Cycle 2 (Charge): cv_safety_timeout: cv_elapsed=1801s > 1800s (V_avg=4.127V, I_avg_abs=0.8973A) | 83.056 | 1.7946 | 0.011096 | 0.617978 | 0.3973 |
| power_cccv | 5854.0 | 1800.0 | Cycle 2 (Charge): cv_safety_timeout: cv_elapsed=1801s > 1800s (V_avg=4.123V, I_avg_abs=0.8673A) | 82.422 | 1.7346 | 0.010510 | 0.609405 | 0.3673 |
| quadratic_cccv | 5854.0 | 1800.0 | Cycle 2 (Charge): cv_safety_timeout: cv_elapsed=1801s > 1800s (V_avg=4.113V, I_avg_abs=0.6852A) | 81.929 | 1.3705 | 0.010377 | 0.527482 | 0.1852 |

## Closest To cv_taper_current

quadratic_cccv is closest by final average cell current gap: 0.1852 A above taper threshold (0.5000 A).

## Notes

- No policy reached cv_taper_current termination in this scenario.
- Comparison used identical phase, safety, arbitration, execution, and pack-sharing logic.
