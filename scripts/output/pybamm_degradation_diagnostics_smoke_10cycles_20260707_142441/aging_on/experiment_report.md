# Experiment Report: pybamm_degradation_diagnostics_smoke_aging_on

**Generated**: 2026-07-07T14:26:01.347529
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

**Wall Time**: 79.3 s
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
| 1 | 0.030587 | 0.022703 |
| 2 | 0.030729 | 0.021202 |
| 3 | 0.030634 | 0.022160 |
| 4 | 0.030696 | 0.021640 |
| 5 | 0.030663 | 0.021827 |
| 6 | 0.030679 | 0.021878 |
| 7 | 0.030662 | 0.021853 |
| 8 | 0.030693 | 0.021716 |
| 9 | 0.030659 | 0.021903 |
| 10 | 0.030691 | 0.021754 |

### SOC-Based Current-Sharing Proxy Trend Audit

- Baseline used: first_valid_full_cycle_kpi
- Raw first cycle_summary value: 0.040000 Ohm
- First valid full-cycle KPI value: 0.030587 Ohm
- Final full-cycle KPI value: 0.030691 Ohm
- Initial: 0.030587 Ohm
- Final: 0.030691 Ohm
- Delta: 0.000105 Ohm
- Delta vs Initial: 0.34%
- Nondecreasing across cycles: False
- Increasing (final > initial): True
- Warning: Initial nominal/default resistance differs from first solved full-cycle resistance; audit trend uses first valid full-cycle KPI baseline.

### get_effective_resistance() Trend Audit

- Baseline used: first_valid_full_cycle_kpi
- Raw first cycle_summary value: 0.020750 Ohm
- First valid full-cycle KPI value: 0.022703 Ohm
- Final full-cycle KPI value: 0.021754 Ohm
- Initial: 0.022703 Ohm
- Final: 0.021754 Ohm
- Delta: -0.000949 Ohm
- Delta vs Initial: -4.18%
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
| 1 | Discharge | 0.00% | 2.566V | Discharge end |
| 2 | Charge | 94.13% | 4.190V | cv_safety_timeout |

**Capacity at end of Full Cycle 1:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 2

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.710V | Discharge end |
| 2 | Charge | 92.71% | 4.184V | cv_safety_timeout |

**Capacity at end of Full Cycle 2:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 3

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.535V | Discharge end |
| 2 | Charge | 93.66% | 4.188V | cv_safety_timeout |

**Capacity at end of Full Cycle 3:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 4

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.688V | Discharge end |
| 2 | Charge | 93.04% | 4.186V | cv_safety_timeout |

**Capacity at end of Full Cycle 4:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 5

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.563V | Discharge end |
| 2 | Charge | 93.37% | 4.187V | cv_safety_timeout |

**Capacity at end of Full Cycle 5:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 6

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.671V | Discharge end |
| 2 | Charge | 93.21% | 4.187V | cv_safety_timeout |

**Capacity at end of Full Cycle 6:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 7

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.575V | Discharge end |
| 2 | Charge | 93.38% | 4.187V | cv_safety_timeout |

**Capacity at end of Full Cycle 7:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 8

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.687V | Discharge end |
| 2 | Charge | 93.07% | 4.186V | cv_safety_timeout |

**Capacity at end of Full Cycle 8:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 9

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.558V | Discharge end |
| 2 | Charge | 93.41% | 4.187V | cv_safety_timeout |

**Capacity at end of Full Cycle 9:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 10

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.00% | 2.686V | Discharge end |
| 2 | Charge | 93.09% | 4.186V | cv_safety_timeout |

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
- Initial: 14617.41 mΩ
- Final: 14621.30 mΩ
- Growth: +0.0%
**Cell B**:
- Initial: 4179.88 mΩ
- Final: 4180.90 mΩ
- Growth: +0.0%

**Selected Variables**: 20

### Cell A

Available: 17 | Unavailable: 3

| Variable | Initial | Final | Delta | Status |
|----------|---------|-------|-------|--------|
| Discharge capacity [A.h] | 0.116454 | 0.111698 | -0.0047561 | available |
| Throughput capacity [A.h] | 97.7238 | 97.7286 | 0.0047561 | available |
| Negative electrode capacity [A.h] | 5.82724 | 5.82724 | -1.35992e-07 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.74309 | 7.74308 | -4.22436e-06 | available |
| LLI [%] | 0.150946 | 0.151001 | 5.55054e-05 | available |
| Loss of lithium inventory [%] | 0.150946 | 0.151001 | 5.55054e-05 | available |
| Loss of lithium inventory, including electrolyte [%] | 0.148146 | 0.1482 | 5.44757e-05 | available |
| LAM_ne [%] | 0.00639638 | 0.00639872 | 2.33359e-06 | available |
| LAM_pe [%] | -2.84217e-14 | -2.84217e-14 | 0 | available |
| Loss of active material in negative electrode [%] | 0.00639638 | 0.00639872 | 2.33359e-06 | available |
| Loss of active material in positive electrode [%] | -2.84217e-14 | -2.84217e-14 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0.0112503 | 0.0112544 | 4.10444e-06 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 14.6174 | 14.6213 | 0.00389042 | available |
| Local ECM resistance [Ohm] | -0.092079 | -0.0913309 | 0.000748077 | available |
| X-averaged negative electrode resistance [Ohm.m2] | 0.00219772 | 0.00219815 | 4.36989e-07 | available |
| X-averaged positive electrode resistance [Ohm.m2] | 0 | 0 | 0 | available |

Unavailable reasons:
- Negative SEI thickness [m]: Variable is not scalar-valued or cannot be converted to float
- Positive SEI thickness [m]: Variable is not scalar-valued or cannot be converted to float
- Negative electrode SEI interfacial current density [A.m-2]: Variable is not scalar-valued or cannot be converted to float


### Cell B

Available: 17 | Unavailable: 3

| Variable | Initial | Final | Delta | Status |
|----------|---------|-------|-------|--------|
| Discharge capacity [A.h] | 0.22218 | 0.218868 | -0.00331228 | available |
| Throughput capacity [A.h] | 96.9591 | 96.9624 | 0.00331228 | available |
| Negative electrode capacity [A.h] | 5.82724 | 5.82724 | -4.19741e-08 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.74292 | 7.74292 | -1.30297e-06 | available |
| LLI [%] | 0.153147 | 0.153164 | 1.71202e-05 | available |
| Loss of lithium inventory [%] | 0.153147 | 0.153164 | 1.71202e-05 | available |
| Loss of lithium inventory, including electrolyte [%] | 0.150306 | 0.150323 | 1.68025e-05 | available |
| LAM_ne [%] | 0.00648928 | 0.00649 | 7.20262e-07 | available |
| LAM_pe [%] | -2.84217e-14 | -2.84217e-14 | 0 | available |
| Loss of active material in negative electrode [%] | 0.00648928 | 0.00649 | 7.20262e-07 | available |
| Loss of active material in positive electrode [%] | -2.84217e-14 | -2.84217e-14 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0.0114137 | 0.011415 | 1.26684e-06 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 4.17988 | 4.1809 | 0.00102508 | available |
| Local ECM resistance [Ohm] | -0.0781711 | -0.0785758 | -0.000404714 | available |
| X-averaged negative electrode resistance [Ohm.m2] | 0.00221511 | 0.00221525 | 1.34877e-07 | available |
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
| Battery negative particle concentration overpotential [V] | V | 4.33599e-09 | 4.14006e-09 | -1.95927e-10 | True |
| Battery particle concentration overpotential [V] | V | 0.0117122 | 0.011522 | -0.000190152 | True |
| Battery positive particle concentration overpotential [V] | V | 0.0117122 | 0.011522 | -0.000190152 | True |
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
| Local ECM resistance [Ohm] | Ohm | -0.092079 | -0.0913309 | 0.000748077 | True |
| Loss of active material in negative electrode [%] | % | 0.00639638 | 0.00639872 | 2.33359e-06 | True |
| Loss of active material in positive electrode [%] | % | -2.84217e-14 | -2.84217e-14 | 0 | True |
| Loss of capacity to negative SEI [A.h] | A.h | 0.0112503 | 0.0112544 | 4.10444e-06 | True |
| Loss of capacity to negative SEI on cracks [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to negative lithium plating [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to positive SEI [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to positive SEI on cracks [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to positive lithium plating [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of lithium due to loss of active material in negative electrode [mol] | mol | 8.8702e-06 | 8.87467e-06 | 4.46662e-09 | True |
| Loss of lithium due to loss of active material in positive electrode [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium inventory [%] | % | 0.150946 | 0.151001 | 5.55054e-05 | True |
| Loss of lithium inventory, including electrolyte [%] | % | 0.148146 | 0.1482 | 5.44757e-05 | True |
| Loss of lithium to negative SEI [mol] | mol | 0.000419765 | 0.000419918 | 1.53142e-07 | True |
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
| Negative particle concentration overpotential [V] | V | 4.33599e-09 | 4.14006e-09 | -1.95927e-10 | True |
| Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Ohmic heating [W] | W | 0 | 0 | 0 | True |
| Ohmic heating per unit electrode-pair area [W.m-2] | W.m-2 | 0 | 0 | 0 | True |
| Particle concentration overpotential [V] | V | 0.0117122 | 0.011522 | -0.000190152 | True |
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
| Positive particle concentration overpotential [V] | V | 0.0117122 | 0.011522 | -0.000190152 | True |
| Resistance [Ohm] | Ohm | 14.6174 | 14.6213 | 0.00389042 | True |
| Separator electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Separator electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Separator electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Separator electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Sum of electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of x-averaged negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | -32613.1 | -32613.1 | 1.36346e-06 | True |
| Sum of x-averaged positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | 36754.5 | 36754.5 | 0.000100636 | True |
| Total lithium in electrolyte [mol] | mol | 0.00536772 | 0.00536772 | 0 | True |
| Total lithium lost from electrolyte [mol] | mol | -9.67108e-16 | -9.67108e-16 | 0 | True |
| Volume-averaged Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative SEI concentration [mol.m-3] | mol.m-3 | 44.0156 | 44.0244 | 0.00875095 | True |
| Volume-averaged negative SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged negative SEI thickness [m] | m | 1.09886e-08 | 1.09908e-08 | 2.18495e-12 | True |
| Volume-averaged negative lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged positive SEI concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged positive SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged positive SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged positive SEI thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| X-averaged SEI film overpotential [V] | V | 0.000186618 | 0.00018665 | 3.19536e-08 | True |
| X-averaged battery concentration overpotential [V] | V | 0.00187926 | 0.00182962 | -4.96354e-05 | True |
| X-averaged battery electrolyte ohmic losses [V] | V | 0.0011465 | 0.00114676 | 2.5793e-07 | True |
| X-averaged battery negative reaction overpotential [V] | V | -0.0101665 | -0.010192 | -2.5448e-05 | True |
| X-averaged battery negative solid phase ohmic losses [V] | V | -3.62958e-07 | -3.62629e-07 | 3.29582e-10 | True |
| X-averaged battery positive reaction overpotential [V] | V | 0.00079882 | 0.000799427 | 6.07347e-07 | True |
| X-averaged battery positive solid phase ohmic losses [V] | V | 0.00038596 | 0.000385926 | -3.37415e-08 | True |
| X-averaged battery reaction overpotential [V] | V | 0.0109654 | 0.0109914 | 2.60553e-05 | True |
| X-averaged battery solid phase ohmic losses [V] | V | 0.000386323 | 0.000386289 | -3.4071e-08 | True |
| X-averaged concentration overpotential [V] | V | 0.00187926 | 0.00182962 | -4.96354e-05 | True |
| X-averaged electrolyte concentration [Molar] | Molar | 1.03623 | 1.03623 | 4.44089e-16 | True |
| X-averaged electrolyte concentration [mol.m-3] | mol.m-3 | 1036.23 | 1036.23 | -2.27374e-13 | True |
| X-averaged electrolyte ohmic losses [V] | V | 0.0011465 | 0.00114676 | 2.5793e-07 | True |
| X-averaged electrolyte overpotential [V] | V | 0.00302576 | 0.00297638 | -4.93775e-05 | True |
| X-averaged electrolyte potential [V] | V | -0.080212 | -0.0802102 | 1.7958e-06 | True |
| X-averaged negative SEI concentration [mol.m-3] | mol.m-3 | 44.0156 | 44.0244 | 0.00875095 | True |
| X-averaged negative SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged negative SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged negative SEI thickness [m] | m | 1.09886e-08 | 1.09908e-08 | 2.18495e-12 | True |
| X-averaged negative electrode SEI film overpotential [V] | V | 0.000186618 | 0.00018665 | 3.19536e-08 | True |
| X-averaged negative electrode SEI interfacial current density [A.m-2] | A.m-2 | -7.3289e-05 | -7.33251e-05 | -3.60498e-08 | True |
| X-averaged negative electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | -28.1382 | -28.152 | -0.0138401 | True |
| X-averaged negative electrode lithium plating interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged negative electrode lithium plating reaction overpotential [V] | V | 0 | 0 | 0 | True |
| X-averaged negative electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged negative electrode ohmic losses [V] | V | -3.62958e-07 | -3.62629e-07 | 3.29582e-10 | True |
| X-averaged negative electrode reaction overpotential [V] | V | -0.0101665 | -0.010192 | -2.5448e-05 | True |
| X-averaged negative electrode resistance [Ohm.m2] | Ohm.m2 | 0.00219772 | 0.00219815 | 4.36989e-07 | True |
| X-averaged negative electrolyte concentration [Molar] | Molar | 0.972809 | 0.973522 | 0.000713631 | True |
| X-averaged negative electrolyte concentration [mol.m-3] | mol.m-3 | 972.809 | 973.522 | 0.713631 | True |
| X-averaged negative electrolyte potential [V] | V | -0.0816665 | -0.081641 | 2.548e-05 | True |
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
| X-averaged positive electrode ohmic losses [V] | V | 0.00038596 | 0.000385926 | -3.37415e-08 | True |
| X-averaged positive electrode reaction overpotential [V] | V | 0.00079882 | 0.000799427 | 6.07347e-07 | True |
| X-averaged positive electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged positive electrolyte concentration [Molar] | Molar | 1.02215 | 1.02157 | -0.00058501 | True |
| X-averaged positive electrolyte concentration [mol.m-3] | mol.m-3 | 1022.15 | 1021.57 | -0.58501 | True |
| X-averaged positive electrolyte potential [V] | V | -0.0786407 | -0.0786646 | -2.38975e-05 | True |
| X-averaged positive electrolyte transport efficiency | N/A | 0.193895 | 0.193895 | 0 | True |
| X-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged reaction overpotential [V] | V | 0.0109654 | 0.0109914 | 2.60553e-05 | True |
| X-averaged separator electrolyte concentration [Molar] | Molar | 1.00321 | 1.00314 | -6.81528e-05 | True |
| X-averaged separator electrolyte concentration [mol.m-3] | mol.m-3 | 1003.21 | 1003.14 | -0.0681528 | True |
| X-averaged separator electrolyte potential [V] | V | -0.0797841 | -0.0797886 | -4.49431e-06 | True |
| X-averaged separator electrolyte transport efficiency | N/A | 0.322216 | 0.322216 | 0 | True |
| X-averaged solid phase ohmic losses [V] | V | 0.000386323 | 0.000386289 | -3.4071e-08 | True |

#### Cell B

Matched variables: 174 | Available: 113 | Unavailable: 61

| Variable | Units | First | Last | Delta | Available |
|----------|-------|-------|------|-------|-----------|
| Battery negative particle concentration overpotential [V] | V | 1.0015e-08 | 9.69012e-09 | -3.24852e-10 | True |
| Battery particle concentration overpotential [V] | V | 0.0304806 | 0.030829 | 0.000348393 | True |
| Battery positive particle concentration overpotential [V] | V | 0.0304806 | 0.030829 | 0.000348393 | True |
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
| Local ECM resistance [Ohm] | Ohm | -0.0781711 | -0.0785758 | -0.000404714 | True |
| Loss of active material in negative electrode [%] | % | 0.00648928 | 0.00649 | 7.20262e-07 | True |
| Loss of active material in positive electrode [%] | % | -2.84217e-14 | -2.84217e-14 | 0 | True |
| Loss of capacity to negative SEI [A.h] | A.h | 0.0114137 | 0.011415 | 1.26684e-06 | True |
| Loss of capacity to negative SEI on cracks [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to negative lithium plating [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to positive SEI [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to positive SEI on cracks [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of capacity to positive lithium plating [A.h] | A.h | 0 | 0 | 0 | True |
| Loss of lithium due to loss of active material in negative electrode [mol] | mol | 9.02628e-06 | 9.02763e-06 | 1.34997e-09 | True |
| Loss of lithium due to loss of active material in positive electrode [mol] | mol | 0 | 0 | 0 | True |
| Loss of lithium inventory [%] | % | 0.153147 | 0.153164 | 1.71202e-05 | True |
| Loss of lithium inventory, including electrolyte [%] | % | 0.150306 | 0.150323 | 1.68025e-05 | True |
| Loss of lithium to negative SEI [mol] | mol | 0.000425861 | 0.000425908 | 4.72674e-08 | True |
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
| Negative particle concentration overpotential [V] | V | 1.0015e-08 | 9.69012e-09 | -3.24852e-10 | True |
| Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Ohmic heating [W] | W | 0 | 0 | 0 | True |
| Ohmic heating per unit electrode-pair area [W.m-2] | W.m-2 | 0 | 0 | 0 | True |
| Particle concentration overpotential [V] | V | 0.0304806 | 0.030829 | 0.000348393 | True |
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
| Positive particle concentration overpotential [V] | V | 0.0304806 | 0.030829 | 0.000348393 | True |
| Resistance [Ohm] | Ohm | 4.17988 | 4.1809 | 0.00102508 | True |
| Separator electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Separator electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Separator electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Separator electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Sum of electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of x-averaged negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | -114807 | -114807 | -0.000154659 | True |
| Sum of x-averaged positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | 129386 | 129386 | -0.0606239 | True |
| Total lithium in electrolyte [mol] | mol | 0.00536772 | 0.00536772 | 1.73472e-18 | True |
| Total lithium lost from electrolyte [mol] | mol | 9.74915e-16 | 9.7318e-16 | -1.73472e-18 | True |
| Volume-averaged Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative SEI concentration [mol.m-3] | mol.m-3 | 44.364 | 44.3667 | 0.00270098 | True |
| Volume-averaged negative SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged negative SEI thickness [m] | m | 1.10756e-08 | 1.10762e-08 | 6.74386e-13 | True |
| Volume-averaged negative lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged negative lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged positive SEI concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged positive SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged positive SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged positive SEI thickness [m] | m | 0 | 0 | 0 | True |
| Volume-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| Volume-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| X-averaged SEI film overpotential [V] | V | 0.000662474 | 0.000662509 | 3.53648e-08 | True |
| X-averaged battery concentration overpotential [V] | V | 0.00634612 | 0.00634713 | 1.00448e-06 | True |
| X-averaged battery electrolyte ohmic losses [V] | V | 0.00400143 | 0.0040019 | 4.66848e-07 | True |
| X-averaged battery negative reaction overpotential [V] | V | -0.0329444 | -0.0329998 | -5.54026e-05 | True |
| X-averaged battery negative solid phase ohmic losses [V] | V | -1.29781e-06 | -1.29751e-06 | 2.97216e-10 | True |
| X-averaged battery positive reaction overpotential [V] | V | 0.00273488 | 0.00273601 | 1.12573e-06 | True |
| X-averaged battery positive solid phase ohmic losses [V] | V | 0.00135698 | 0.00135711 | 1.34464e-07 | True |
| X-averaged battery reaction overpotential [V] | V | 0.0356793 | 0.0357358 | 5.65283e-05 | True |
| X-averaged battery solid phase ohmic losses [V] | V | 0.00135827 | 0.00135841 | 1.34167e-07 | True |
| X-averaged concentration overpotential [V] | V | 0.00634612 | 0.00634713 | 1.00448e-06 | True |
| X-averaged electrolyte concentration [Molar] | Molar | 1.03623 | 1.03623 | -4.44089e-16 | True |
| X-averaged electrolyte concentration [mol.m-3] | mol.m-3 | 1036.23 | 1036.23 | 0 | True |
| X-averaged electrolyte ohmic losses [V] | V | 0.00400143 | 0.0040019 | 4.66848e-07 | True |
| X-averaged electrolyte overpotential [V] | V | 0.0103476 | 0.010349 | 1.47133e-06 | True |
| X-averaged electrolyte potential [V] | V | -0.0534427 | -0.0533865 | 5.6208e-05 | True |
| X-averaged negative SEI concentration [mol.m-3] | mol.m-3 | 44.364 | 44.3667 | 0.00270098 | True |
| X-averaged negative SEI on cracks concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged negative SEI on cracks thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged negative SEI thickness [m] | m | 1.10756e-08 | 1.10762e-08 | 6.74386e-13 | True |
| X-averaged negative electrode SEI film overpotential [V] | V | 0.000662474 | 0.000662509 | 3.53648e-08 | True |
| X-averaged negative electrode SEI interfacial current density [A.m-2] | A.m-2 | -0.000114307 | -0.00011443 | -1.23484e-07 | True |
| X-averaged negative electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged negative electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | -43.8862 | -43.9336 | -0.0474094 | True |
| X-averaged negative electrode lithium plating interfacial current density [A.m-2] | A.m-2 | 0 | 0 | 0 | True |
| X-averaged negative electrode lithium plating reaction overpotential [V] | V | 0 | 0 | 0 | True |
| X-averaged negative electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | 0 | 0 | 0 | True |
| X-averaged negative electrode ohmic losses [V] | V | -1.29781e-06 | -1.29751e-06 | 2.97216e-10 | True |
| X-averaged negative electrode reaction overpotential [V] | V | -0.0329444 | -0.0329998 | -5.54026e-05 | True |
| X-averaged negative electrode resistance [Ohm.m2] | Ohm.m2 | 0.00221511 | 0.00221525 | 1.34877e-07 | True |
| X-averaged negative electrolyte concentration [Molar] | Molar | 0.909503 | 0.909488 | -1.48877e-05 | True |
| X-averaged negative electrolyte concentration [mol.m-3] | mol.m-3 | 909.503 | 909.488 | -0.0148877 | True |
| X-averaged negative electrolyte potential [V] | V | -0.0584118 | -0.0583564 | 5.54384e-05 | True |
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
| X-averaged positive electrode ohmic losses [V] | V | 0.00135698 | 0.00135711 | 1.34464e-07 | True |
| X-averaged positive electrode reaction overpotential [V] | V | 0.00273488 | 0.00273601 | 1.12573e-06 | True |
| X-averaged positive electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged positive electrolyte concentration [Molar] | Molar | 1.07452 | 1.07453 | 9.51436e-06 | True |
| X-averaged positive electrolyte concentration [mol.m-3] | mol.m-3 | 1074.52 | 1074.53 | 0.00951436 | True |
| X-averaged positive electrolyte potential [V] | V | -0.0480643 | -0.0480074 | 5.69097e-05 | True |
| X-averaged positive electrolyte transport efficiency | N/A | 0.193895 | 0.193895 | 0 | True |
| X-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged reaction overpotential [V] | V | 0.0356793 | 0.0357358 | 5.65283e-05 | True |
| X-averaged separator electrolyte concentration [Molar] | Molar | 1.00713 | 1.00714 | 1.35013e-05 | True |
| X-averaged separator electrolyte concentration [mol.m-3] | mol.m-3 | 1007.13 | 1007.14 | 0.0135013 | True |
| X-averaged separator electrolyte potential [V] | V | -0.052046 | -0.0519888 | 5.72513e-05 | True |
| X-averaged separator electrolyte transport efficiency | N/A | 0.322216 | 0.322216 | 0 | True |
| X-averaged solid phase ohmic losses [V] | V | 0.00135827 | 0.00135841 | 1.34167e-07 | True |

## Termination Analysis

**Primary Reason**: cv_safety_timeout: cv_elapsed=1860s > 1800s (V_avg=4.186V, I_avg_abs=0.2834A)
**Completion**: ✅ Normal

**Termination Counts** (by cause):
- CV Timeout: 10
- CV Taper: 0
- Voltage Limit: 10
- Max Cycle Time: 0

## Generated Artifacts

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260707_142601/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260707_142601/cycle_summary.csv`
- **Full Cycle Degradation Csv**: `scripts/output/aging_cycle_summary_20260707_142601/full_cycle_degradation.csv`
- **Full Cycle Degradation Delta Csv**: `scripts/output/aging_cycle_summary_20260707_142601/full_cycle_degradation_delta.csv`
- **Get Effective Resistance Vs Cycle Png**: `scripts/output/pybamm_degradation_diagnostics_smoke_10cycles_20260707_142441/aging_on/get_effective_resistance_vs_cycle.png`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260707_142601`
- **Soc Based Current Sharing Resistance Proxy Vs Cycle Png**: `scripts/output/pybamm_degradation_diagnostics_smoke_10cycles_20260707_142441/aging_on/soc_based_current_sharing_resistance_proxy_vs_cycle.png`
