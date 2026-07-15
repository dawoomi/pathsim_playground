# Experiment Report: pybamm_degradation_diagnostics_smoke_aging_off

**Generated**: 2026-07-07T14:26:53.731006
**Backend**: PyBaMMCellModel

## Status: ✅ PASS

## Configuration

| Parameter | Value |
|-----------|-------|
| Charge Voltage Target | 4.200 V |
| Discharge Cutoff | 2.500 V |
| CV Safety Timeout | 1800 s |
| CV Taper Current | 5.0% C |
| Pack Current | 2.00 A |
| Cell A Capacity | 3.00 Ah |
| Cell B Capacity | 2.70 Ah |

## Runtime Statistics

**Wall Time**: 51.3 s
**Full Cycles**: 10/10 completed
**Events** (Charge/Discharge): 20/20 executed

## Main KPI

| Cycle | Capacity (Ah) | SOH (%) |
|-------|---------------|---------|
| 1 | 5.7000 | 100.00 |
| 2 | 5.7000 | 100.00 |
| 3 | 5.7000 | 100.00 |
| 4 | 5.7000 | 100.00 |
| 5 | 5.7000 | 100.00 |
| 6 | 5.7000 | 100.00 |
| 7 | 5.7000 | 100.00 |
| 8 | 5.7000 | 100.00 |
| 9 | 5.7000 | 100.00 |
| 10 | 5.7000 | 100.00 |

## Current-Sharing Diagnostics

**Metric**: SOC-based current-sharing resistance proxy [Ohm]
**Disclaimer**: This resistance proxy is derived from SOC and used for current-sharing calculations. It is not a direct PyBaMM degradation-resistance metric.

| Cycle | SOC-based current-sharing resistance proxy [Ohm] | get_effective_resistance() [Ohm] |
|-------|--------------------------------------------|------------------------------|
| 1 | 0.030585 | 0.022556 |
| 2 | 0.030714 | 0.021209 |
| 3 | 0.030650 | 0.021784 |
| 4 | 0.030683 | 0.021617 |
| 5 | 0.030667 | 0.021582 |
| 6 | 0.030682 | 0.021630 |
| 7 | 0.030667 | 0.021581 |
| 8 | 0.030682 | 0.021630 |
| 9 | 0.030667 | 0.021581 |
| 10 | 0.030682 | 0.021630 |

### SOC-Based Current-Sharing Proxy Trend Audit

- Baseline used: first_valid_full_cycle_kpi
- Raw first cycle_summary value: 0.040000 Ohm
- First valid full-cycle KPI value: 0.030585 Ohm
- Final full-cycle KPI value: 0.030682 Ohm
- Initial: 0.030585 Ohm
- Final: 0.030682 Ohm
- Delta: 0.000097 Ohm
- Delta vs Initial: 0.32%
- Nondecreasing across cycles: False
- Increasing (final > initial): True
- Warning: Initial nominal/default resistance differs from first solved full-cycle resistance; audit trend uses first valid full-cycle KPI baseline.

### get_effective_resistance() Trend Audit

- Baseline used: first_valid_full_cycle_kpi
- Raw first cycle_summary value: 0.020588 Ohm
- First valid full-cycle KPI value: 0.022556 Ohm
- Final full-cycle KPI value: 0.021630 Ohm
- Initial: 0.022556 Ohm
- Final: 0.021630 Ohm
- Delta: -0.000926 Ohm
- Delta vs Initial: -4.11%
- Nondecreasing across cycles: False
- Increasing (final > initial): False
- Warning: Initial event-level effective resistance differs from first full-cycle value; audit trend uses first valid full-cycle KPI baseline.

## Metric Validity

- FCC source: nominal_derived
- SOH source: nominal_derived
- Nominal capacity: Static configured nameplate/reference capacity used for placeholder FCC/SOH reporting.
- Throughput capacity: PyBaMM cumulative throughput diagnostic used for observability and trend checks, not physical FCC.
- Degradation diagnostics: PyBaMM model variables queried for LLI/LAM/SEI/resistance observability.
- Resistance proxy: SOC-based current-sharing resistance proxy [Ohm]. This resistance proxy is derived from SOC and used for current-sharing calculations. It is not a direct PyBaMM degradation-resistance metric.
- Diagnostic resistance note: Resistance [Ohm] is a PyBaMM model-derived diagnostic proxy and is not a validated experimental DCIR measurement.
- Physical FCC candidate: Not yet implemented. Requires validated degradation-aware or measured full-capacity definition.
- Physical SOH: Unavailable until a validated physical FCC definition exists.
- Reporting rule: Nominal-derived FCC/SOH placeholders must never be presented as physical degradation SOH.
- Note: FCC/SOH fields remain nominal-derived placeholders and are not physical degradation SOH.

## Cycle Summary

### Full Cycle 1

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.567V | Discharge end |
| 2 | Charge | 94.15% | 4.190V | cv_safety_timeout |

**Capacity at end of Full Cycle 1:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 2

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.712V | Discharge end |
| 2 | Charge | 92.86% | 4.185V | cv_safety_timeout |

**Capacity at end of Full Cycle 2:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 3

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.554V | Discharge end |
| 2 | Charge | 93.50% | 4.187V | cv_safety_timeout |

**Capacity at end of Full Cycle 3:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 4

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.684V | Discharge end |
| 2 | Charge | 93.17% | 4.186V | cv_safety_timeout |

**Capacity at end of Full Cycle 4:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 5

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.582V | Discharge end |
| 2 | Charge | 93.33% | 4.186V | cv_safety_timeout |

**Capacity at end of Full Cycle 5:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 6

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.675V | Discharge end |
| 2 | Charge | 93.18% | 4.187V | cv_safety_timeout |

**Capacity at end of Full Cycle 6:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 7

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.583V | Discharge end |
| 2 | Charge | 93.33% | 4.186V | cv_safety_timeout |

**Capacity at end of Full Cycle 7:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 8

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.675V | Discharge end |
| 2 | Charge | 93.18% | 4.187V | cv_safety_timeout |

**Capacity at end of Full Cycle 8:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 9

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.583V | Discharge end |
| 2 | Charge | 93.33% | 4.186V | cv_safety_timeout |

**Capacity at end of Full Cycle 9:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 10

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.675V | Discharge end |
| 2 | Charge | 93.18% | 4.187V | cv_safety_timeout |

**Capacity at end of Full Cycle 10:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

## Capacity Retention

**Metric Source**: FCC=nominal_derived, SOH=nominal_derived
**Interpretation**: FCC/SOH fields remain nominal-derived placeholders and are not physical degradation SOH.

**Pack FCC Retention**: 100.0%
- Initial: 5.700 Ah
- Final: 5.700 Ah
- Cell A: 100.0%
- Cell B: 100.0%

## Degradation Diagnostics

### Diagnostic Resistance (PyBaMM Variable)

**Cell A**:
- Initial: 14940.93 mΩ
- Final: 14944.84 mΩ
- Growth: +0.0%
**Cell B**:
- Initial: 4180.74 mΩ
- Final: 4184.10 mΩ
- Growth: +0.1%

**Selected Variables**: 20

### Cell A

Available: 17 | Unavailable: 3

| Variable | Initial | Final | Delta | Status |
|----------|---------|-------|-------|--------|
| Discharge capacity [A.h] | 0.112375 | 0.107722 | -0.00465381 | available |
| Throughput capacity [A.h] | 97.8014 | 97.8061 | 0.00465381 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75457 | 7.75457 | -1.77636e-15 | available |
| LLI [%] | -2.70589e-10 | -2.70632e-10 | -4.26326e-14 | available |
| Loss of lithium inventory [%] | -2.70589e-10 | -2.70632e-10 | -4.26326e-14 | available |
| Loss of lithium inventory, including electrolyte [%] | -2.65274e-10 | -2.65374e-10 | -9.9476e-14 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 14.9409 | 14.9448 | 0.00390647 | available |
| Local ECM resistance [Ohm] | -0.0922627 | -0.0914799 | 0.000782784 | available |
| X-averaged negative electrode resistance [Ohm.m2] | 0 | 0 | 0 | available |
| X-averaged positive electrode resistance [Ohm.m2] | 0 | 0 | 0 | available |

Unavailable reasons:
- Negative SEI thickness [m]: Variable is not scalar-valued or cannot be converted to float
- Positive SEI thickness [m]: Variable is not scalar-valued or cannot be converted to float
- Negative electrode SEI interfacial current density [A.m-2]: Variable is not scalar-valued or cannot be converted to float


### Cell B

Available: 17 | Unavailable: 3

| Variable | Initial | Final | Delta | Status |
|----------|---------|-------|-------|--------|
| Discharge capacity [A.h] | 0.228167 | 0.217257 | -0.0109093 | available |
| Throughput capacity [A.h] | 97.0724 | 97.0833 | 0.0109093 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75457 | 7.75457 | 7.10543e-15 | available |
| LLI [%] | -2.64265e-10 | -2.6435e-10 | -8.52651e-14 | available |
| Loss of lithium inventory [%] | -2.64265e-10 | -2.6435e-10 | -8.52651e-14 | available |
| Loss of lithium inventory, including electrolyte [%] | -2.5868e-10 | -2.58737e-10 | -5.68434e-14 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 4.18074 | 4.1841 | 0.00336316 | available |
| Local ECM resistance [Ohm] | -0.0769913 | -0.0783307 | -0.00133941 | available |
| X-averaged negative electrode resistance [Ohm.m2] | 0 | 0 | 0 | available |
| X-averaged positive electrode resistance [Ohm.m2] | 0 | 0 | 0 | available |

Unavailable reasons:
- Negative SEI thickness [m]: Variable is not scalar-valued or cannot be converted to float
- Positive SEI thickness [m]: Variable is not scalar-valued or cannot be converted to float
- Negative electrode SEI interfacial current density [A.m-2]: Variable is not scalar-valued or cannot be converted to float

### PyBaMM Keyword Variable Availability

Search terms: resistance, overpotential, sei, loss of lithium, loss of active material, plating, electrolyte, ohmic

#### Cell A

Matched variables: 174 | Available: 113 | Unavailable: 61

| Variable | Units | First | Last | Delta | Available |
|----------|-------|-------|------|-------|-----------|
| Battery negative particle concentration overpotential [V] | V | 3.83114e-09 | 3.66087e-09 | -1.70264e-10 | True |
| Battery particle concentration overpotential [V] | V | 0.0115778 | 0.0113821 | -0.000195723 | True |
| Battery positive particle concentration overpotential [V] | V | 0.0115778 | 0.0113821 | -0.000195723 | True |
| Contact overpotential [V] | V | 0 | 0 | 0 | True |
| Electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Electrolyte concentration concatenation [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Electrolyte convection flux [mol.m-2.s-1] | mol.m-2.s-1 | N/A | N/A | N/A | False |
| Electrolyte current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Electrolyte diffusion flux [mol.m-2.s-1] | mol.m-2.s-1 | N/A | N/A | N/A | False |
| Electrolyte flux [mol.m-2.s-1] | mol.m-2.s-1 | N/A | N/A | N/A | False |
| Electrolyte migration flux [mol.m-2.s-1] | mol.m-2.s-1 | N/A | N/A | N/A | False |
| Electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Gradient of electrolyte potential [V.m-1] | V.m-1 | N/A | N/A | N/A | False |
| Gradient of negative electrolyte potential [V.m-1] | V.m-1 | N/A | N/A | N/A | False |
| Gradient of positive electrolyte potential [V.m-1] | V.m-1 | N/A | N/A | N/A | False |
| Gradient of separator electrolyte potential [V.m-1] | V.m-1 | N/A | N/A | N/A | False |
| Local ECM resistance [Ohm] | Ohm | -0.0922627 | -0.0914799 | 0.000782784 | True |
| Loss of active material in negative electrode [%] | % | 2.84217e-14 | 2.84217e-14 | 0 | True |
| Loss of active material in positive electrode [%] | % | 0 | 0 | 0 | True |
| Loss of capacity to negative SEI [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to negative SEI on cracks [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to negative lithium plating [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to positive SEI [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to positive SEI on cracks [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to positive lithium plating [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of lithium due to loss of active material in negative electrode [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium due to loss of active material in positive electrode [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium inventory [%] | % | -2.70589e-10 | -2.70632e-10 | -4.26326e-14 | True |
| Loss of lithium inventory, including electrolyte [%] | % | -2.65274e-10 | -2.65374e-10 | -9.9476e-14 | True |
| Loss of lithium to negative SEI [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium to negative SEI on cracks [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium to negative lithium plating [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium to positive SEI [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium to positive SEI on cracks [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium to positive lithium plating [mol] | mol | 0 | 0 | 0 | True |
| Negative SEI concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Negative SEI on cracks concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Negative SEI on cracks thickness [m] | m | N/A | N/A | N/A | False |
| Negative SEI thickness [m] | m | N/A | N/A | N/A | False |
| Negative current collector Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Negative electrode SEI film overpotential [V] | V | N/A | N/A | N/A | False |
| Negative electrode SEI interfacial current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Negative electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Negative electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Negative electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Negative electrode lithium plating interfacial current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Negative electrode lithium plating reaction overpotential [V] | V | N/A | N/A | N/A | False |
| Negative electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Negative electrode ohmic losses [V] | V | N/A | N/A | N/A | False |
| Negative electrode reaction overpotential [V] | V | N/A | N/A | N/A | False |
| Negative electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Negative electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Negative electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Negative electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Negative lithium plating concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Negative lithium plating thickness [m] | m | N/A | N/A | N/A | False |
| Negative particle concentration overpotential [V] | V | 3.83114e-09 | 3.66087e-09 | -1.70264e-10 | True |
| Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Ohmic heating [W] | W | 0 | 0 | 0 | True |
| Ohmic heating per unit electrode-pair area [W.m-2] | W.m-2 | 0 | 0 | 0 | True |
| Particle concentration overpotential [V] | V | 0.0115778 | 0.0113821 | -0.000195723 | True |
| Positive SEI concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Positive SEI on cracks concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Positive SEI on cracks thickness [m] | m | N/A | N/A | N/A | False |
| Positive SEI thickness [m] | m | N/A | N/A | N/A | False |
| Positive current collector Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Positive electrode SEI film overpotential [V] | V | N/A | N/A | N/A | False |
| Positive electrode SEI interfacial current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Positive electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Positive electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Positive electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Positive electrode lithium plating interfacial current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Positive electrode lithium plating reaction overpotential [V] | V | N/A | N/A | N/A | False |
| Positive electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Positive electrode ohmic losses [V] | V | N/A | N/A | N/A | False |
| Positive electrode reaction overpotential [V] | V | N/A | N/A | N/A | False |
| Positive electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Positive electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Positive electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Positive electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Positive lithium plating concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Positive lithium plating thickness [m] | m | N/A | N/A | N/A | False |
| Positive particle concentration overpotential [V] | V | 0.0115778 | 0.0113821 | -0.000195723 | True |
| Resistance [Ohm] | Ohm | 14.9409 | 14.9448 | 0.00390647 | True |
| Separator electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Separator electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Separator electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Separator electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Sum of electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of x-averaged negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | -31911.7 | -31911.7 | 7.93381e-07 | True |
| Sum of x-averaged positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | 35964 | 35964 | -1.63459e-06 | True |
| Total lithium in electrolyte [mol] | mol | 0.00536772 | 0.00536772 | 8.67362e-19 | True |
| Total lithium lost from electrolyte [mol] | mol | 7.27716e-16 | 7.26849e-16 | -8.67362e-19 | True |
| Volume-averaged Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative SEI concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged negative SEI thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged negative lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged positive SEI concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged positive SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged positive SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged positive SEI thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| X-averaged SEI film overpotential [V] | V | 0 | 0 | 0 | True |
| X-averaged battery concentration overpotential [V] | V | 0.0018425 | 0.00179352 | -4.89803e-05 | True |
| X-averaged battery electrolyte ohmic losses [V] | V | 0.00112334 | 0.00112361 | 2.66932e-07 | True |
| X-averaged battery negative reaction overpotential [V] | V | -0.0100585 | -0.0100839 | -2.53126e-05 | True |
| X-averaged battery negative solid phase ohmic losses [V] | V | -3.54434e-07 | -3.54104e-07 | 3.29878e-10 | True |
| X-averaged battery positive reaction overpotential [V] | V | 0.000782131 | 0.000782714 | 5.83704e-07 | True |
| X-averaged battery positive solid phase ohmic losses [V] | V | 0.000377683 | 0.000377648 | -3.49784e-08 | True |
| X-averaged battery reaction overpotential [V] | V | 0.0108407 | 0.0108666 | 2.58963e-05 | True |
| X-averaged battery solid phase ohmic losses [V] | V | 0.000378037 | 0.000378002 | -3.53083e-08 | True |
| X-averaged concentration overpotential [V] | V | 0.0018425 | 0.00179352 | -4.89803e-05 | True |
| X-averaged electrolyte concentration [Molar] | Molar | 1.03623 | 1.03623 | -6.66134e-16 | True |
| X-averaged electrolyte concentration [mol.m-3] | mol.m-3 | 1036.23 | 1036.23 | 6.82121e-13 | True |
| X-averaged electrolyte ohmic losses [V] | V | 0.00112334 | 0.00112361 | 2.66932e-07 | True |
| X-averaged electrolyte overpotential [V] | V | 0.00296585 | 0.00291713 | -4.87134e-05 | True |
| X-averaged electrolyte potential [V] | V | -0.0805353 | -0.0805334 | 1.94513e-06 | True |
| X-averaged negative SEI concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged negative SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged negative SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged negative SEI thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI film overpotential [V] | V | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged negative electrode lithium plating interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged negative electrode lithium plating reaction overpotential [V] | V | 0 | 0 | 0 | True |
| X-averaged negative electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged negative electrode ohmic losses [V] | V | -3.54434e-07 | -3.54104e-07 | 3.29878e-10 | True |
| X-averaged negative electrode reaction overpotential [V] | V | -0.0100585 | -0.0100839 | -2.53126e-05 | True |
| X-averaged negative electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged negative electrolyte concentration [Molar] | Molar | 0.973336 | 0.97404 | 0.000704406 | True |
| X-averaged negative electrolyte concentration [mol.m-3] | mol.m-3 | 973.336 | 974.04 | 0.704406 | True |
| X-averaged negative electrolyte potential [V] | V | -0.0819611 | -0.0819358 | 2.53126e-05 | True |
| X-averaged negative electrolyte transport efficiency | N/A | 0.125 | 0.125 | 0 | True |
| X-averaged negative lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged negative lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged positive SEI concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged positive SEI thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged positive electrode SEI film overpotential [V] | V | 0 | 0 | 0 | True |
| X-averaged positive electrode SEI interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged positive electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged positive electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged positive electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged positive electrode lithium plating interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged positive electrode lithium plating reaction overpotential [V] | V | 0 | 0 | 0 | True |
| X-averaged positive electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged positive electrode ohmic losses [V] | V | 0.000377683 | 0.000377648 | -3.49784e-08 | True |
| X-averaged positive electrode reaction overpotential [V] | V | 0.000782131 | 0.000782714 | 5.83704e-07 | True |
| X-averaged positive electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged positive electrolyte concentration [Molar] | Molar | 1.02172 | 1.02114 | -0.000577236 | True |
| X-averaged positive electrolyte concentration [mol.m-3] | mol.m-3 | 1021.72 | 1021.14 | -0.577236 | True |
| X-averaged positive electrolyte potential [V] | V | -0.0789953 | -0.0790187 | -2.34008e-05 | True |
| X-averaged positive electrolyte transport efficiency | N/A | 0.193895 | 0.193895 | 0 | True |
| X-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged reaction overpotential [V] | V | 0.0108407 | 0.0108666 | 2.58963e-05 | True |
| X-averaged separator electrolyte concentration [Molar] | Molar | 1.00318 | 1.00311 | -6.82197e-05 | True |
| X-averaged separator electrolyte concentration [mol.m-3] | mol.m-3 | 1003.18 | 1003.11 | -0.0682197 | True |
| X-averaged separator electrolyte potential [V] | V | -0.0801144 | -0.0801186 | -4.2851e-06 | True |
| X-averaged separator electrolyte transport efficiency | N/A | 0.322216 | 0.322216 | 0 | True |
| X-averaged solid phase ohmic losses [V] | V | 0.000378037 | 0.000378002 | -3.53083e-08 | True |

#### Cell B

Matched variables: 174 | Available: 113 | Unavailable: 61

| Variable | Units | First | Last | Delta | Available |
|----------|-------|-------|------|-------|-----------|
| Battery negative particle concentration overpotential [V] | V | 9.79625e-09 | 8.78539e-09 | -1.01086e-09 | True |
| Battery particle concentration overpotential [V] | V | 0.0298211 | 0.0309707 | 0.00114966 | True |
| Battery positive particle concentration overpotential [V] | V | 0.0298211 | 0.0309707 | 0.00114966 | True |
| Contact overpotential [V] | V | 0 | 0 | 0 | True |
| Electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Electrolyte concentration concatenation [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Electrolyte convection flux [mol.m-2.s-1] | mol.m-2.s-1 | N/A | N/A | N/A | False |
| Electrolyte current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Electrolyte diffusion flux [mol.m-2.s-1] | mol.m-2.s-1 | N/A | N/A | N/A | False |
| Electrolyte flux [mol.m-2.s-1] | mol.m-2.s-1 | N/A | N/A | N/A | False |
| Electrolyte migration flux [mol.m-2.s-1] | mol.m-2.s-1 | N/A | N/A | N/A | False |
| Electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Gradient of electrolyte potential [V.m-1] | V.m-1 | N/A | N/A | N/A | False |
| Gradient of negative electrolyte potential [V.m-1] | V.m-1 | N/A | N/A | N/A | False |
| Gradient of positive electrolyte potential [V.m-1] | V.m-1 | N/A | N/A | N/A | False |
| Gradient of separator electrolyte potential [V.m-1] | V.m-1 | N/A | N/A | N/A | False |
| Local ECM resistance [Ohm] | Ohm | -0.0769913 | -0.0783307 | -0.00133941 | True |
| Loss of active material in negative electrode [%] | % | 2.84217e-14 | 2.84217e-14 | 0 | True |
| Loss of active material in positive electrode [%] | % | 0 | 0 | 0 | True |
| Loss of capacity to negative SEI [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to negative SEI on cracks [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to negative lithium plating [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to positive SEI [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to positive SEI on cracks [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to positive lithium plating [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of lithium due to loss of active material in negative electrode [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium due to loss of active material in positive electrode [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium inventory [%] | % | -2.64265e-10 | -2.6435e-10 | -8.52651e-14 | True |
| Loss of lithium inventory, including electrolyte [%] | % | -2.5868e-10 | -2.58737e-10 | -5.68434e-14 | True |
| Loss of lithium to negative SEI [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium to negative SEI on cracks [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium to negative lithium plating [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium to positive SEI [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium to positive SEI on cracks [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium to positive lithium plating [mol] | mol | 0 | 0 | 0 | True |
| Negative SEI concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Negative SEI on cracks concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Negative SEI on cracks thickness [m] | m | N/A | N/A | N/A | False |
| Negative SEI thickness [m] | m | N/A | N/A | N/A | False |
| Negative current collector Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Negative electrode SEI film overpotential [V] | V | N/A | N/A | N/A | False |
| Negative electrode SEI interfacial current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Negative electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Negative electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Negative electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Negative electrode lithium plating interfacial current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Negative electrode lithium plating reaction overpotential [V] | V | N/A | N/A | N/A | False |
| Negative electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Negative electrode ohmic losses [V] | V | N/A | N/A | N/A | False |
| Negative electrode reaction overpotential [V] | V | N/A | N/A | N/A | False |
| Negative electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Negative electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Negative electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Negative electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Negative lithium plating concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Negative lithium plating thickness [m] | m | N/A | N/A | N/A | False |
| Negative particle concentration overpotential [V] | V | 9.79625e-09 | 8.78539e-09 | -1.01086e-09 | True |
| Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Ohmic heating [W] | W | 0 | 0 | 0 | True |
| Ohmic heating per unit electrode-pair area [W.m-2] | W.m-2 | 0 | 0 | 0 | True |
| Particle concentration overpotential [V] | V | 0.0298211 | 0.0309707 | 0.00114966 | True |
| Positive SEI concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Positive SEI on cracks concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Positive SEI on cracks thickness [m] | m | N/A | N/A | N/A | False |
| Positive SEI thickness [m] | m | N/A | N/A | N/A | False |
| Positive current collector Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Positive electrode SEI film overpotential [V] | V | N/A | N/A | N/A | False |
| Positive electrode SEI interfacial current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Positive electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Positive electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Positive electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Positive electrode lithium plating interfacial current density [A.m-2] | A.m-2 | N/A | N/A | N/A | False |
| Positive electrode lithium plating reaction overpotential [V] | V | N/A | N/A | N/A | False |
| Positive electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Positive electrode ohmic losses [V] | V | N/A | N/A | N/A | False |
| Positive electrode reaction overpotential [V] | V | N/A | N/A | N/A | False |
| Positive electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Positive electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Positive electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Positive electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Positive lithium plating concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Positive lithium plating thickness [m] | m | N/A | N/A | N/A | False |
| Positive particle concentration overpotential [V] | V | 0.0298211 | 0.0309707 | 0.00114966 | True |
| Resistance [Ohm] | Ohm | 4.18074 | 4.1841 | 0.00336316 | True |
| Separator electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Separator electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Separator electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Separator electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Sum of electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of x-averaged negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | -114719 | -114719 | -0.00630064 | True |
| Sum of x-averaged positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | 129287 | 129285 | -2.02421 | True |
| Total lithium in electrolyte [mol] | mol | 0.00536772 | 0.00536772 | -2.60209e-18 | True |
| Total lithium lost from electrolyte [mol] | mol | 1.90299e-15 | 1.90559e-15 | 2.60209e-18 | True |
| Volume-averaged Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative SEI concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged negative SEI thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged negative lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged positive SEI concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged positive SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged positive SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged positive SEI thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| X-averaged SEI film overpotential [V] | V | 0 | 0 | 0 | True |
| X-averaged battery concentration overpotential [V] | V | 0.00634466 | 0.00634782 | 3.16118e-06 | True |
| X-averaged battery electrolyte ohmic losses [V] | V | 0.00400046 | 0.00400208 | 1.62648e-06 | True |
| X-averaged battery negative reaction overpotential [V] | V | -0.0330298 | -0.0332158 | -0.000185956 | True |
| X-averaged battery negative solid phase ohmic losses [V] | V | -1.29607e-06 | -1.29504e-06 | 1.02595e-09 | True |
| X-averaged battery positive reaction overpotential [V] | V | 0.00273074 | 0.0027344 | 3.66048e-06 | True |
| X-averaged battery positive solid phase ohmic losses [V] | V | 0.0013557 | 0.00135614 | 4.38827e-07 | True |
| X-averaged battery reaction overpotential [V] | V | 0.0357606 | 0.0359502 | 0.000189617 | True |
| X-averaged battery solid phase ohmic losses [V] | V | 0.001357 | 0.00135744 | 4.37801e-07 | True |
| X-averaged concentration overpotential [V] | V | 0.00634466 | 0.00634782 | 3.16118e-06 | True |
| X-averaged electrolyte concentration [Molar] | Molar | 1.03623 | 1.03623 | 2.22045e-16 | True |
| X-averaged electrolyte concentration [mol.m-3] | mol.m-3 | 1036.23 | 1036.23 | 2.27374e-13 | True |
| X-averaged electrolyte ohmic losses [V] | V | 0.00400046 | 0.00400208 | 1.62648e-06 | True |
| X-averaged electrolyte overpotential [V] | V | 0.0103451 | 0.0103499 | 4.78766e-06 | True |
| X-averaged electrolyte potential [V] | V | -0.0540208 | -0.0538324 | 0.000188471 | True |
| X-averaged negative SEI concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged negative SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged negative SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged negative SEI thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI film overpotential [V] | V | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged negative electrode lithium plating interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged negative electrode lithium plating reaction overpotential [V] | V | 0 | 0 | 0 | True |
| X-averaged negative electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged negative electrode ohmic losses [V] | V | -1.29607e-06 | -1.29504e-06 | 1.02595e-09 | True |
| X-averaged negative electrode reaction overpotential [V] | V | -0.0330298 | -0.0332158 | -0.000185956 | True |
| X-averaged negative electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged negative electrolyte concentration [Molar] | Molar | 0.909523 | 0.909476 | -4.69795e-05 | True |
| X-averaged negative electrolyte concentration [mol.m-3] | mol.m-3 | 909.523 | 909.476 | -0.0469795 | True |
| X-averaged negative electrolyte potential [V] | V | -0.0589889 | -0.0588029 | 0.000185957 | True |
| X-averaged negative electrolyte transport efficiency | N/A | 0.125 | 0.125 | 0 | True |
| X-averaged negative lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged negative lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged positive SEI concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged positive SEI thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged positive electrode SEI film overpotential [V] | V | 0 | 0 | 0 | True |
| X-averaged positive electrode SEI interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged positive electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged positive electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged positive electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged positive electrode lithium plating interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged positive electrode lithium plating reaction overpotential [V] | V | 0 | 0 | 0 | True |
| X-averaged positive electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged positive electrode ohmic losses [V] | V | 0.0013557 | 0.00135614 | 4.38827e-07 | True |
| X-averaged positive electrode reaction overpotential [V] | V | 0.00273074 | 0.0027344 | 3.66048e-06 | True |
| X-averaged positive electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged positive electrolyte concentration [Molar] | Molar | 1.0745 | 1.07453 | 2.92928e-05 | True |
| X-averaged positive electrolyte concentration [mol.m-3] | mol.m-3 | 1074.5 | 1074.53 | 0.0292928 | True |
| X-averaged positive electrolyte potential [V] | V | -0.0486438 | -0.048453 | 0.000190745 | True |
| X-averaged positive electrolyte transport efficiency | N/A | 0.193895 | 0.193895 | 0 | True |
| X-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged reaction overpotential [V] | V | 0.0357606 | 0.0359502 | 0.000189617 | True |
| X-averaged separator electrolyte concentration [Molar] | Molar | 1.00714 | 1.00719 | 4.58852e-05 | True |
| X-averaged separator electrolyte concentration [mol.m-3] | mol.m-3 | 1007.14 | 1007.19 | 0.0458852 | True |
| X-averaged separator electrolyte potential [V] | V | -0.0526233 | -0.0524313 | 0.000192 | True |
| X-averaged separator electrolyte transport efficiency | N/A | 0.322216 | 0.322216 | 0 | True |
| X-averaged solid phase ohmic losses [V] | V | 0.001357 | 0.00135744 | 4.37801e-07 | True |

## Termination Analysis

**Primary Reason**: cv_safety_timeout: cv_elapsed=1860s > 1800s (V_avg=4.187V, I_avg_abs=0.2773A)
**Completion**: ✅ Normal

**Termination Counts** (by cause):
- CV Timeout: 10
- CV Taper: 0
- Voltage Limit: 10
- Max Cycle Time: 0

## Generated Artifacts

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260707_142653/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260707_142653/cycle_summary.csv`
- **Full Cycle Degradation Csv**: `scripts/output/aging_cycle_summary_20260707_142653/full_cycle_degradation.csv`
- **Full Cycle Degradation Delta Csv**: `scripts/output/aging_cycle_summary_20260707_142653/full_cycle_degradation_delta.csv`
- **Get Effective Resistance Vs Cycle Png**: `scripts/output/pybamm_degradation_diagnostics_smoke_10cycles_20260707_142441/aging_off/get_effective_resistance_vs_cycle.png`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260707_142653`
- **Soc Based Current Sharing Resistance Proxy Vs Cycle Png**: `scripts/output/pybamm_degradation_diagnostics_smoke_10cycles_20260707_142441/aging_off/soc_based_current_sharing_resistance_proxy_vs_cycle.png`
