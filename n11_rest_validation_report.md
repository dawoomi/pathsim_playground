# N11 - Rest Recovery + 10 Cycle Validation

## Purpose
Validate realistic battery behavior with rest periods restored using voltage hierarchy configuration.

## Configuration
- charge_voltage_target_v: 4.20 V
- charge_voltage_limit_v: 4.25 V (derived: 4.20 × 1.01 → 4.25)
- Upper voltage cut-off [V]: 4.30 V (derived: 4.20 + 0.10)
- Rest after discharge: 1800 s
- Rest after charge: 1800 s

## Test Plan
- Phase 1: 2-cycle sanity check (part of 10-cycle run)
- Phase 2: 10 complete cycles

## Cycle Summary
| Cycle | Discharge | Rest1 [s] | Charge | Rest2 [s] | End SOC_A [%] | End SOC_B [%] | Gap [%] | Vavg [V] |
|---:|---|---:|---|---:|---:|---:|---:|---:|
| 1 | time_limit           |   1800 | capacity_limit: cv_t |   1800 |  99.39 |  99.34 |  0.06 | 4.1927 |
| 2 | time_limit           |   1800 | capacity_limit: cv_t |   1800 |  99.39 |  99.33 |  0.06 | 4.1926 |
| 3 | time_limit           |   1800 | capacity_limit: cv_t |   1800 |  99.39 |  99.33 |  0.06 | 4.1926 |
| 4 | time_limit           |   1800 | capacity_limit: cv_t |   1800 |  99.39 |  99.34 |  0.06 | 4.1927 |
| 5 | time_limit           |   1800 | capacity_limit: cv_t |   1800 |  99.38 |  99.33 |  0.06 | 4.1926 |
| 6 | time_limit           |   1800 | capacity_limit: cv_t |   1800 |  99.38 |  99.32 |  0.06 | 4.1926 |
| 7 | time_limit           |   1800 | capacity_limit: cv_t |   1800 |  99.38 |  99.33 |  0.06 | 4.1926 |
| 8 | time_limit           |   1800 | capacity_limit: cv_t |   1800 |  99.39 |  99.33 |  0.06 | 4.1926 |
| 9 | time_limit           |   1800 | capacity_limit: cv_t |   1800 |  99.39 |  99.33 |  0.06 | 4.1926 |
| 10 | time_limit           |   1800 | capacity_limit: cv_t |   1800 |  99.38 |  99.33 |  0.06 | 4.1926 |

## Results Summary
- Cycles completed: 10/10
- Charge cv_taper_current terminations: 10/10
- Wrapper error count: 0
- max |KCL|: 1.253e-10 A
- max |KVL_A|: 9.848e-10 V
- max |KVL_B|: 9.848e-10 V

## PASS Criteria
✓ All 10 cycles complete: True
✓ Charge termination by cv_taper_current: True
✓ No wrapper errors: True
✓ KCL/KVL near machine precision: True

## Verdict
PASS

## Recommendation
Ready for 100-cycle study
