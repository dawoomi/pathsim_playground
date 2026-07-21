# Gate N8: Contact Resistance / Layout Sensitivity Validation

## Purpose
Validate that equalization current magnitude and Vbus placement respond
to RcA/RcB values in a physically plausible way under Sequence A adapter coupling.

## Prior Gate Summary
- Gate N7 PASS: physically plausible voltage-domain equalization confirmed.
- Current magnitude scaled with voltage mismatch; KCL/KVL near machine precision.
- Gate N8 extends this to resistance parameter sensitivity.

## Sign Convention
- `Ia > 0`: Cell A discharges. `Ia < 0`: Cell A charges.
- At `Ipack=0`, `Va > Vb` => `Ia > 0`, `Ib < 0`.

## Expected Physical Relationships
At rest (`Ipack=0`):
```
|Ieq| ≈ |Va - Vb| / (RcA + RcB)
Vbus  = (Va * RcB + Vb * RcA) / (RcA + RcB)
```
- Increasing `RcA + RcB` reduces `|Ieq|`.
- Decreasing `RcA + RcB` increases `|Ieq|`.
- Asymmetric `RcA/RcB` at same total shifts `Vbus`, leaves `|Ieq|` similar.

## Resistance Case Matrix

| Case | RcA (ohm) | RcB (ohm) | Rc_total (ohm) | Description |
|---|---|---|---|---|
| R0 | 0.10 | 0.10 | 0.20 | Symmetric baseline |
| R1 | 0.50 | 0.50 | 1.00 | Higher total |
| R2 | 0.03 | 0.03 | 0.06 | Lower total (floor set by PyBaMM DFN max-voltage limit) |
| R3 | 0.15 | 0.05 | 0.20 | Asymmetric A-side larger |
| R4 | 0.05 | 0.15 | 0.20 | Asymmetric B-side larger |

## Result Summary

| Case | Rc_total | initial vgap | initial |Ieq| | final |Ieq| | initial Vbus | PASS/FAIL |
|---|---|---|---|---|---|---|
| R0 | 0.20 | 0.156055111 | 0.780276 | 0.341912 | 4.120107557 | PASS |
| R1 | 1.00 | 0.156055111 | 0.156055 | 0.124893 | 4.120107557 | PASS |
| R2 | 0.06 | 0.156055111 | 2.600919 | 1.160628 | 4.120107557 | PASS |
| R3 | 0.20 | 0.156055111 | 0.780276 | 0.341912 | 4.081093779 | PASS |
| R4 | 0.20 | 0.156055111 | 0.780276 | 0.341912 | 4.159121335 | PASS |

## Current Scaling Check (R2 > R0 > R1)
- Result: PASS
- |I_R2|=2.600919 > |I_R0|=0.780276 > |I_R1|=0.156055

## Vbus Shift Check (R3/R4 asymmetry)
- Result: PASS
- |I_R3|=0.780276, |I_R4|=0.780276 (ref R0=0.780276)  |  Vbus_R3=4.081094, Vbus_R0=4.120108, Vbus_R4=4.159121

## Residual Summary

| Case | max KCL (A) | max KVL_A (V) | max KVL_B (V) | oscillation |
|---|---|---|---|---|
| R0 | 0.000e+00 | 5.862e-14 | 5.862e-14 | False |
| R1 | 0.000e+00 | 1.066e-14 | 1.066e-14 | False |
| R2 | 0.000e+00 | 5.918e-12 | 5.919e-12 | False |
| R3 | 0.000e+00 | 4.441e-14 | 7.816e-14 | False |
| R4 | 0.000e+00 | 7.905e-14 | 4.530e-14 | False |

## Per-Case Details
### Case R0: RcA=0.1, RcB=0.1
- Result: **PASS**
- Initial voltage gap: 0.156055111 V
- Final voltage gap: 0.068382415 V
- Initial |Ieq|: 0.780276 A
- Final |Ieq|: 0.341912 A
- Initial Vbus: 4.120107557 V
- Voltage gap decreased: True
- Current decreased: True
- Equalization observed: True
- Oscillation detected: False
- max KCL: 0.000e+00 A
- max KVL_A: 5.862e-14 V
- max KVL_B: 5.862e-14 V
- SOC gap initial (secondary): 19.900000 %
- SOC gap final (secondary): 17.181888 %

### Case R1: RcA=0.5, RcB=0.5
- Result: **PASS**
- Initial voltage gap: 0.156055111 V
- Final voltage gap: 0.124893143 V
- Initial |Ieq|: 0.156055 A
- Final |Ieq|: 0.124893 A
- Initial Vbus: 4.120107557 V
- Voltage gap decreased: True
- Current decreased: True
- Equalization observed: True
- Oscillation detected: False
- max KCL: 0.000e+00 A
- max KVL_A: 1.066e-14 V
- max KVL_B: 1.066e-14 V
- SOC gap initial (secondary): 19.900000 %
- SOC gap final (secondary): 19.021087 %

### Case R2: RcA=0.03, RcB=0.03
- Result: **PASS**
- Initial voltage gap: 0.156055111 V
- Final voltage gap: 0.069637654 V
- Initial |Ieq|: 2.600919 A
- Final |Ieq|: 1.160628 A
- Initial Vbus: 4.120107557 V
- Voltage gap decreased: True
- Current decreased: True
- Equalization observed: True
- Oscillation detected: False
- max KCL: 0.000e+00 A
- max KVL_A: 5.918e-12 V
- max KVL_B: 5.919e-12 V
- SOC gap initial (secondary): 19.900000 %
- SOC gap final (secondary): 15.361570 %

### Case R3: RcA=0.15, RcB=0.05
- Result: **PASS**
- Initial voltage gap: 0.156055111 V
- Final voltage gap: 0.068382415 V
- Initial |Ieq|: 0.780276 A
- Final |Ieq|: 0.341912 A
- Initial Vbus: 4.081093779 V
- Voltage gap decreased: True
- Current decreased: True
- Equalization observed: True
- Oscillation detected: False
- max KCL: 0.000e+00 A
- max KVL_A: 4.441e-14 V
- max KVL_B: 7.816e-14 V
- SOC gap initial (secondary): 19.900000 %
- SOC gap final (secondary): 17.181888 %

### Case R4: RcA=0.05, RcB=0.15
- Result: **PASS**
- Initial voltage gap: 0.156055111 V
- Final voltage gap: 0.068382415 V
- Initial |Ieq|: 0.780276 A
- Final |Ieq|: 0.341912 A
- Initial Vbus: 4.159121335 V
- Voltage gap decreased: True
- Current decreased: True
- Equalization observed: True
- Oscillation detected: False
- max KCL: 0.000e+00 A
- max KVL_A: 7.905e-14 V
- max KVL_B: 4.530e-14 V
- SOC gap initial (secondary): 19.900000 %
- SOC gap final (secondary): 17.181888 %

## PASS / FAIL Verdict
**PASS**

## Interpretation
Contact resistance sensitivity is electrically plausible under isolated Sequence A adapter coupling.

- Higher total contact resistance produces lower equalization current.
- Lower total contact resistance produces higher equalization current.
- Asymmetric resistance at equal total mainly shifts Vbus, not current magnitude.
- KCL residual remains zero; KVL residuals remain at machine precision.
- No unstable oscillation observed across any resistance configuration.

## Limitations
- Isolated adapter PoC. Not a production layout or pack validation.
- Contact resistance is applied as a fixed scalar per branch.
- No temperature, aging, or degradation coupling in resistance values.
- SOC is reported as secondary diagnostic only.

## Next Recommended Gate
- Gate N9: Pack current superposition validation.
  Combine `Ipack != 0` with passive equalization behavior.
  Validate that KCL/KVL remain consistent and current sharing is physically plausible
  when an external pack current is applied alongside an SOC/voltage mismatch.
