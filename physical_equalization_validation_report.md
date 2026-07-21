# Gate N7: Physical Equalization Behavior Validation Report

## Validation Goal
Confirm that equalization behavior is physically plausible across four
mismatch scenarios using voltage-domain metrics only.
SOC-based conclusions are prohibited.

## Sign Convention
- `Ia > 0`: Cell A discharges into bus.
- `Ia < 0`: Cell A charges from bus.
- At `Ipack = 0`, `Va > Vb` => `Ia > 0`, `Ib < 0`.

## Primary Pass Criteria
1. Equalization current magnitude scales with initial voltage mismatch (D > B > C).
2. Voltage gap decreases over the run for mismatch cases.
3. Current magnitude decreases as equilibrium is approached.
4. KCL/KVL residuals remain near zero.
5. No unstable oscillation in voltage gap.
6. Case A (equal SOC) produces near-zero equalization current.

## Case Summary

| Case | SOC_A | SOC_B | initial vgap | final vgap | initial |I| | final |I| | eq observed | PASS/FAIL |
|---|---|---|---|---|---|---|---|---|
| A | 80% | 80% | 0.000000000 | 0.000000000 | 0.000000 | 0.000000 | False | PASS |
| B | 100% | 80% | 0.156055111 | 0.068382415 | 0.780276 | 0.341912 | True | PASS |
| C | 55% | 50% | 0.047473922 | 0.024493116 | 0.237370 | 0.122466 | True | PASS |
| D | 100% | 20% | 0.712946288 | 0.375564525 | 3.564731 | 1.877823 | True | PASS |

## Scaling Check (B/C/D)
- Result: PASS
- |I_D|=3.564731 > |I_B|=0.780276 > |I_C|=0.237370

## Residual Summary

| Case | max KCL | max KVL_A | max KVL_B | oscillation |
|---|---|---|---|---|
| A | 0.000e+00 | 9.877e-13 | 9.877e-13 | False |
| B | 0.000e+00 | 5.862e-14 | 5.862e-14 | False |
| C | 0.000e+00 | 2.087e-14 | 2.087e-14 | False |
| D | 0.000e+00 | 6.395e-14 | 6.395e-14 | False |

## Per-Case Details
### Case A: SOC_A=80%, SOC_B=80%
- Result: **PASS**
- Initial voltage gap: 0.000000000 V
- Final voltage gap: 0.000000000 V
- Initial current magnitude: 0.000000 A
- Final current magnitude: 0.000000 A
- Voltage gap decreased: False
- Current decreased: False
- Equalization observed: False
- Oscillation detected: False
- Wrapper error: False
- max KCL: 0.000e+00 A
- max KVL_A: 9.877e-13 V
- max KVL_B: 9.877e-13 V

### Case B: SOC_A=100%, SOC_B=80%
- Result: **PASS**
- Initial voltage gap: 0.156055111 V
- Final voltage gap: 0.068382415 V
- Initial current magnitude: 0.780276 A
- Final current magnitude: 0.341912 A
- Voltage gap decreased: True
- Current decreased: True
- Equalization observed: True
- Oscillation detected: False
- Wrapper error: False
- max KCL: 0.000e+00 A
- max KVL_A: 5.862e-14 V
- max KVL_B: 5.862e-14 V

### Case C: SOC_A=55%, SOC_B=50%
- Result: **PASS**
- Initial voltage gap: 0.047473922 V
- Final voltage gap: 0.024493116 V
- Initial current magnitude: 0.237370 A
- Final current magnitude: 0.122466 A
- Voltage gap decreased: True
- Current decreased: True
- Equalization observed: True
- Oscillation detected: False
- Wrapper error: False
- max KCL: 0.000e+00 A
- max KVL_A: 2.087e-14 V
- max KVL_B: 2.087e-14 V

### Case D: SOC_A=100%, SOC_B=20%
- Result: **PASS**
- Initial voltage gap: 0.712946288 V
- Final voltage gap: 0.375564525 V
- Initial current magnitude: 3.564731 A
- Final current magnitude: 1.877823 A
- Voltage gap decreased: True
- Current decreased: True
- Equalization observed: True
- Oscillation detected: False
- Wrapper error: False
- max KCL: 0.000e+00 A
- max KVL_A: 6.395e-14 V
- max KVL_B: 6.395e-14 V

## Overall Result
**PASS**

## Interpretation
Equalization behavior is physically plausible in the voltage domain:
- Current magnitude scales with initial voltage mismatch across cases.
- Voltage gap decreases as cells approach equilibrium.
- Current magnitude decreases as voltage gap narrows.
- KCL/KVL residuals remain near machine precision.
- No unstable oscillation observed.

This validates the Sequence A adapter coupling produces
electrically consistent equalization behavior across a range of mismatch magnitudes.

## Limitations
- Isolated PoC only. Not production pack validation.
- Voltage-domain analysis only; SOC conclusions not drawn.
- Large mismatch (Case D) may produce high branch currents;
  PyBaMM DFN step failures are handled gracefully (state preserved).
- Contact resistance values are fixed at 0.1 ohm symmetric.
