# Gate 2 True Parallel Rest Equalization Summary

## Configuration

- Capacity per cell [Ah]: 5.0
- Initial SOC A [%]: 100.0
- Initial SOC B [%]: 80.0
- External pack current [A]: 0.0
- RcA [Ohm]: 0.1
- RcB [Ohm]: 0.1
- dt [s]: 30.0
- Rest duration [s]: 1800.0

## Artifacts

- CSV: scripts/output/true_parallel_gate2_smoke_20260713_143002/gate2_true_parallel_rest_equalization.csv

## Initial State

- Va [V]: 4.1981351128
- Vb [V]: 4.0420800013
- Ia [A]: 0.7802755574
- Ib [A]: -0.7802755574
- SOC A [%]: 99.9000000000
- SOC B [%]: 80.0000000000
- SOC gap [%]: 19.9000000000

## Final State

- Va [V]: 4.1269383560
- Vb [V]: 4.0819627271
- Vbus [V]: 4.1044505416
- Ia [A]: 0.2248781450
- Ib [A]: -0.2248781450
- SOC A [%]: 96.6863622063
- SOC B [%]: 83.2136377937
- SOC gap [%]: 13.4727244126

## Criteria

- Ipack remains 0: PASS (max abs Ipack = 0.000e+00 A)
- Nonzero opposite-sign branch currents when Va != Vb: PASS
- Ia + Ib approximately equals 0: PASS (max mismatch = 0.000e+00 A)
- SOC_A decreases if Va > Vb: PASS
- SOC_B increases if Va > Vb: PASS
- SOC gap decreases over rest: PASS
- Vbus relation holds: PASS (max residual = 0.000e+00 V)

## Diagnostics

- Max abs balancing current [A]: 0.7802755574
- Overall Gate 2 result: PASS
