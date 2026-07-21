# Gate N5: Multi-Step Adapter Coupling Validation Report

## Case
N5-A: Rest equalization
- `Ipack = 0`
- `SOC_A_initial > SOC_B_initial` (100% vs 80%)
- `RcA = RcB = 0.1 ohm`
- Validation window: 600 s per dt

## Sign Convention
- `Ia > 0`: Cell A discharges into bus.
- `Ia < 0`: Cell A is charged from bus.
- At `Ipack = 0`, if `Va > Vb` then expected `Ia > 0`, `Ib < 0`.

## Primary Pass Criteria
1. Non-zero opposite-sign branch currents while `Va != Vb`.
2. KCL residual max <= 1e-9 A.
3. KVL residuals max <= 1e-9 V.
4. Voltage gap magnitude decreasing over the run.

## SOC Gap Note
SOC gap is a secondary indicator only and is not used as a primary pass/fail criterion.

## Timestep Sweep Results

| dt_s | n_steps | PASS/FAIL | max KCL residual | max KVL_A residual | max KVL_B residual | initial voltage gap | final voltage gap | equalization observed |
|---|---|---|---|---|---|---|---|---|
| 0.1 | 6000 | PASS | 0.000e+00 | 4.174e-14 | 4.174e-14 | 0.156055111 | 0.068589422 | True |
| 1.0 | 600 | PASS | 0.000e+00 | 4.174e-14 | 4.263e-14 | 0.156055111 | 0.068570805 | True |
| 10.0 | 60 | PASS | 0.000e+00 | 5.862e-14 | 5.862e-14 | 0.156055111 | 0.068382415 | True |
| 60.0 | 10 | PASS | 0.000e+00 | 6.484e-14 | 6.661e-14 | 0.156055111 | 0.067395964 | True |

## Per-dt Details
### dt = 0.1 s
- Result: PASS
- Steps: 6000
- Initial SOC gap: 19.900000000 %
- Final SOC gap: 17.196953448 %
- Initial voltage gap: 0.156055111 V
- Final voltage gap: 0.068589422 V
- max |KCL residual|: 0.000e+00 A
- max |KVL_A residual|: 4.174e-14 V
- max |KVL_B residual|: 4.174e-14 V
- Equalization observed: True

### dt = 1.0 s
- Result: PASS
- Steps: 600
- Initial SOC gap: 19.900000000 %
- Final SOC gap: 17.195622192 %
- Initial voltage gap: 0.156055111 V
- Final voltage gap: 0.068570805 V
- max |KCL residual|: 0.000e+00 A
- max |KVL_A residual|: 4.174e-14 V
- max |KVL_B residual|: 4.263e-14 V
- Equalization observed: True

### dt = 10.0 s
- Result: PASS
- Steps: 60
- Initial SOC gap: 19.900000000 %
- Final SOC gap: 17.181888042 %
- Initial voltage gap: 0.156055111 V
- Final voltage gap: 0.068382415 V
- max |KCL residual|: 0.000e+00 A
- max |KVL_A residual|: 5.862e-14 V
- max |KVL_B residual|: 5.862e-14 V
- Equalization observed: True

### dt = 60.0 s
- Result: PASS
- Steps: 10
- Initial SOC gap: 19.900000000 %
- Final SOC gap: 17.103457390 %
- Initial voltage gap: 0.156055111 V
- Final voltage gap: 0.067395964 V
- max |KCL residual|: 0.000e+00 A
- max |KVL_A residual|: 6.484e-14 V
- max |KVL_B residual|: 6.661e-14 V
- Equalization observed: True

## Overall Result
**PASS**

## Conclusion
Sequence A adapter coupling is electrically consistent over multiple steps. Non-zero opposite-sign equalization currents were produced at Ipack=0 while Va != Vb. KCL and KVL residuals remained near machine precision. Voltage gap magnitude decreased as expected.
