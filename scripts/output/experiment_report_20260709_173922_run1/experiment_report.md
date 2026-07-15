# Experiment Report: run_1

**Generated**: 2026-07-09T17:39:22.373368
**Backend**: PyBaMM DFN (Chen2020)

## Status: ⚠️ WARNING

### Warnings
- Simulation incomplete: 1/2 cycles

## Configuration

| Parameter | Value |
|-----------|-------|
| Charge Voltage Target | 4.190 V |
| Discharge Cutoff | 3.000 V |
| CV Safety Timeout | 43200 s |
| CV Taper Current | 5.0% C |
| Pack Current | 9.50 A |
| Cell A Capacity | 5.00 Ah |
| Cell B Capacity | 4.50 Ah |

## Runtime Statistics

**Wall Time**: 292.8 s
**Full Cycles**: 1/2 completed
**Events** (Charge/Discharge): 2/4 executed

## Main KPI

| Cycle | Capacity (Ah) | SOH (%) |
|-------|---------------|---------|
| 1 | 9.5000 | 100.00 |

## Current-Sharing Diagnostics

**Metric**: SOC-based current-sharing resistance proxy [Ohm]
**Disclaimer**: This resistance proxy is derived from SOC and used for current-sharing calculations. It is not a direct PyBaMM degradation-resistance metric.

| Cycle | SOC-based current-sharing resistance proxy [Ohm] | get_effective_resistance() [Ohm] |
|-------|--------------------------------------------|------------------------------|
| 1 | 0.031867 | 0.027575 |

### SOC-Based Current-Sharing Proxy Trend Audit

- Baseline used: first_valid_full_cycle_kpi
- Raw first cycle_summary value: 0.039505 Ohm
- First valid full-cycle KPI value: 0.031867 Ohm
- Final full-cycle KPI value: 0.031867 Ohm
- Initial: 0.031867 Ohm
- Final: 0.031867 Ohm
- Delta: 0.000000 Ohm
- Delta vs Initial: 0.00%
- Nondecreasing across cycles: True
- Increasing (final > initial): False
- Warning: Initial nominal/default resistance differs from first solved full-cycle resistance; audit trend uses first valid full-cycle KPI baseline.

### get_effective_resistance() Trend Audit

- Baseline used: first_valid_full_cycle_kpi
- Raw first cycle_summary value: 0.016405 Ohm
- First valid full-cycle KPI value: 0.027575 Ohm
- Final full-cycle KPI value: 0.027575 Ohm
- Initial: 0.027575 Ohm
- Final: 0.027575 Ohm
- Delta: 0.000000 Ohm
- Delta vs Initial: 0.00%
- Nondecreasing across cycles: True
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
| 1 | Discharge | 4.95% | 3.382V | Discharge end |
| 2 | Charge | 81.33% | 4.190V | Max Cycle Time |

**Capacity at end of Full Cycle 1:**
- Pack: 9.500 Ah | Cell A: 5.000 Ah | Cell B: 4.500 Ah
- SOH: 100.0%
- Source: nominal_derived

## Capacity Retention

**Metric Source**: FCC=nominal_derived, SOH=nominal_derived
**Interpretation**: FCC/SOH fields remain nominal-derived placeholders and are not physical degradation SOH.

**Pack FCC Retention**: 100.0%
- Initial: 9.500 Ah
- Final: 9.500 Ah
- Cell A: 100.0%
- Cell B: 100.0%

## Degradation Diagnostics

### Diagnostic Resistance (PyBaMM Variable)

**Cell A**:
- Initial: 678.19 mΩ
- Final: 678.19 mΩ
- Growth: +0.0%
**Cell B**:
- Initial: 4554610.65 mΩ
- Final: 4554610.74 mΩ
- Growth: +0.0%

**Selected Variables**: 20

### Cell A

Available: 17 | Unavailable: 3

| Variable | Initial | Final | Delta | Status |
|----------|---------|-------|-------|--------|
| Discharge capacity [A.h] | 1.79918 | 1.79901 | -0.000171906 | available |
| Throughput capacity [A.h] | 7.20129 | 7.20146 | 0.000171906 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75457 | 7.75457 | 7.99361e-15 | available |
| LLI [%] | -4.43379e-12 | -4.36273e-12 | 7.10543e-14 | available |
| Loss of lithium inventory [%] | -4.43379e-12 | -4.36273e-12 | 7.10543e-14 | available |
| Loss of lithium inventory, including electrolyte [%] | -4.37694e-12 | -4.33431e-12 | 4.26326e-14 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 0.678187 | 0.678194 | 7.66955e-06 | available |
| Local ECM resistance [Ohm] | -0.0501433 | -0.0501445 | -1.14297e-06 | available |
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
| Discharge capacity [A.h] | 0.0517854 | 0.0517851 | -2.54927e-07 | available |
| Throughput capacity [A.h] | 8.93969 | 8.93969 | 2.54927e-07 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75457 | 7.75457 | 1.77636e-15 | available |
| LLI [%] | -3.08091e-11 | -3.07239e-11 | 8.52651e-14 | available |
| Loss of lithium inventory [%] | -3.08091e-11 | -3.07239e-11 | 8.52651e-14 | available |
| Loss of lithium inventory, including electrolyte [%] | -3.02123e-11 | -3.02691e-11 | -5.68434e-14 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 4554.61 | 4554.61 | 9.2361e-05 | available |
| Local ECM resistance [Ohm] | -0.100627 | -0.100624 | 3.1553e-06 | available |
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
| Battery negative particle concentration overpotential [V] | V | -0.005036 | -0.00502355 | 1.24494e-05 | True |
| Battery particle concentration overpotential [V] | V | 0.113998 | 0.114002 | 4.3811e-06 | True |
| Battery positive particle concentration overpotential [V] | V | 0.108962 | 0.108979 | 1.68305e-05 | True |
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
| Local ECM resistance [Ohm] | Ohm | -0.0501433 | -0.0501445 | -1.14297e-06 | True |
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
| Loss of lithium inventory [%] | % | -4.43379e-12 | -4.36273e-12 | 7.10543e-14 | True |
| Loss of lithium inventory, including electrolyte [%] | % | -4.37694e-12 | -4.33431e-12 | 4.26326e-14 | True |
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
| Negative particle concentration overpotential [V] | V | -0.005036 | -0.00502355 | 1.24494e-05 | True |
| Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Ohmic heating [W] | W | 0 | 0 | 0 | True |
| Ohmic heating per unit electrode-pair area [W.m-2] | W.m-2 | 0 | 0 | 0 | True |
| Particle concentration overpotential [V] | V | 0.113998 | 0.114002 | 4.3811e-06 | True |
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
| Positive particle concentration overpotential [V] | V | 0.108962 | 0.108979 | 1.68305e-05 | True |
| Resistance [Ohm] | Ohm | 0.678187 | 0.678194 | 7.66955e-06 | True |
| Separator electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Separator electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Separator electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Separator electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Sum of electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of x-averaged negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | -707758 | -707758 | 1.37661e-06 | True |
| Sum of x-averaged positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | 797632 | 797632 | -7.50378e-06 | True |
| Total lithium in electrolyte [mol] | mol | 0.00536772 | 0.00536772 | 0 | True |
| Total lithium lost from electrolyte [mol] | mol | -9.54098e-18 | -9.54098e-18 | 0 | True |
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
| X-averaged battery concentration overpotential [V] | V | 0.0406412 | 0.0406398 | -1.34829e-06 | True |
| X-averaged battery electrolyte ohmic losses [V] | V | 0.025779 | 0.0257815 | 2.50248e-06 | True |
| X-averaged battery negative reaction overpotential [V] | V | -0.108195 | -0.108197 | -1.51593e-06 | True |
| X-averaged battery negative solid phase ohmic losses [V] | V | -8.26151e-06 | -8.26135e-06 | 1.59642e-10 | True |
| X-averaged battery positive reaction overpotential [V] | V | 0.0134522 | 0.0134523 | 8.30071e-08 | True |
| X-averaged battery positive solid phase ohmic losses [V] | V | 0.00845938 | 0.00845933 | -5.57454e-08 | True |
| X-averaged battery reaction overpotential [V] | V | 0.121647 | 0.121649 | 1.59894e-06 | True |
| X-averaged battery solid phase ohmic losses [V] | V | 0.00846765 | 0.00846759 | -5.59051e-08 | True |
| X-averaged concentration overpotential [V] | V | 0.0406412 | 0.0406398 | -1.34829e-06 | True |
| X-averaged electrolyte concentration [Molar] | Molar | 1.03623 | 1.03623 | 0 | True |
| X-averaged electrolyte concentration [mol.m-3] | mol.m-3 | 1036.23 | 1036.23 | 0 | True |
| X-averaged electrolyte ohmic losses [V] | V | 0.025779 | 0.0257815 | 2.50248e-06 | True |
| X-averaged electrolyte overpotential [V] | V | 0.0664201 | 0.0664213 | 1.15419e-06 | True |
| X-averaged electrolyte potential [V] | V | 0.0269335 | 0.0269402 | 6.62895e-06 | True |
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
| X-averaged negative electrode ohmic losses [V] | V | -8.26151e-06 | -8.26135e-06 | 1.59642e-10 | True |
| X-averaged negative electrode reaction overpotential [V] | V | -0.108195 | -0.108197 | -1.51593e-06 | True |
| X-averaged negative electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged negative electrolyte concentration [Molar] | Molar | 0.503629 | 0.503619 | -1.00074e-05 | True |
| X-averaged negative electrolyte concentration [mol.m-3] | mol.m-3 | 503.629 | 503.619 | -0.0100074 | True |
| X-averaged negative electrolyte potential [V] | V | -0.00493978 | -0.0049337 | 6.08562e-06 | True |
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
| X-averaged positive electrode ohmic losses [V] | V | 0.00845938 | 0.00845933 | -5.57454e-08 | True |
| X-averaged positive electrode reaction overpotential [V] | V | 0.0134522 | 0.0134523 | 8.30071e-08 | True |
| X-averaged positive electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged positive electrolyte concentration [Molar] | Molar | 1.43455 | 1.43456 | 9.97531e-06 | True |
| X-averaged positive electrolyte concentration [mol.m-3] | mol.m-3 | 1434.55 | 1434.56 | 0.00997531 | True |
| X-averaged positive electrolyte potential [V] | V | 0.0614804 | 0.0614876 | 7.23981e-06 | True |
| X-averaged positive electrolyte transport efficiency | N/A | 0.193895 | 0.193895 | 0 | True |
| X-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged reaction overpotential [V] | V | 0.121647 | 0.121649 | 1.59894e-06 | True |
| X-averaged separator electrolyte concentration [Molar] | Molar | 0.923264 | 0.923257 | -6.99938e-06 | True |
| X-averaged separator electrolyte concentration [mol.m-3] | mol.m-3 | 923.264 | 923.257 | -0.00699938 | True |
| X-averaged separator electrolyte potential [V] | V | 0.0355891 | 0.0355958 | 6.63821e-06 | True |
| X-averaged separator electrolyte transport efficiency | N/A | 0.322216 | 0.322216 | 0 | True |
| X-averaged solid phase ohmic losses [V] | V | 0.00846765 | 0.00846759 | -5.59051e-08 | True |

#### Cell B

Matched variables: 174 | Available: 113 | Unavailable: 61

| Variable | Units | First | Last | Delta | Available |
|----------|-------|-------|------|-------|-----------|
| Battery negative particle concentration overpotential [V] | V | 7.85058e-09 | 7.85056e-09 | -2.43139e-14 | True |
| Battery particle concentration overpotential [V] | V | 4.06935e-05 | 4.06906e-05 | -2.90039e-09 | True |
| Battery positive particle concentration overpotential [V] | V | 4.07013e-05 | 4.06984e-05 | -2.90042e-09 | True |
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
| Local ECM resistance [Ohm] | Ohm | -0.100627 | -0.100624 | 3.1553e-06 | True |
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
| Loss of lithium inventory [%] | % | -3.08091e-11 | -3.07239e-11 | 8.52651e-14 | True |
| Loss of lithium inventory, including electrolyte [%] | % | -3.02123e-11 | -3.02691e-11 | -5.68434e-14 | True |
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
| Negative particle concentration overpotential [V] | V | 7.85058e-09 | 7.85056e-09 | -2.43139e-14 | True |
| Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Ohmic heating [W] | W | 0 | 0 | 0 | True |
| Ohmic heating per unit electrode-pair area [W.m-2] | W.m-2 | 0 | 0 | 0 | True |
| Particle concentration overpotential [V] | V | 4.06935e-05 | 4.06906e-05 | -2.90039e-09 | True |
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
| Positive particle concentration overpotential [V] | V | 4.07013e-05 | 4.06984e-05 | -2.90042e-09 | True |
| Resistance [Ohm] | Ohm | 4554.61 | 4554.61 | 9.2361e-05 | True |
| Separator electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Separator electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Separator electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Separator electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Sum of electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of x-averaged negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | -104.884 | -104.884 | 1.57885e-06 | True |
| Sum of x-averaged positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | 118.202 | 118.202 | -1.89939e-06 | True |
| Total lithium in electrolyte [mol] | mol | 0.00536772 | 0.00536772 | 1.73472e-18 | True |
| Total lithium lost from electrolyte [mol] | mol | 0 | -1.73472e-18 | -1.73472e-18 | True |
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
| X-averaged battery concentration overpotential [V] | V | 6.20655e-06 | 6.20655e-06 | -3.3524e-12 | True |
| X-averaged battery electrolyte ohmic losses [V] | V | 3.89228e-06 | 3.89228e-06 | -1.95682e-12 | True |
| X-averaged battery negative reaction overpotential [V] | V | -3.7687e-05 | -3.7687e-05 | -8.31345e-12 | True |
| X-averaged battery negative solid phase ohmic losses [V] | V | -1.07257e-09 | -1.07257e-09 | 7.67658e-17 | True |
| X-averaged battery positive reaction overpotential [V] | V | 2.62145e-06 | 2.62145e-06 | 4.61853e-14 | True |
| X-averaged battery positive solid phase ohmic losses [V] | V | 1.24687e-06 | 1.24687e-06 | 1.60494e-12 | True |
| X-averaged battery reaction overpotential [V] | V | 4.03085e-05 | 4.03085e-05 | 8.35963e-12 | True |
| X-averaged battery solid phase ohmic losses [V] | V | 1.24794e-06 | 1.24794e-06 | 1.60486e-12 | True |
| X-averaged concentration overpotential [V] | V | 6.20655e-06 | 6.20655e-06 | -3.3524e-12 | True |
| X-averaged electrolyte concentration [Molar] | Molar | 1.03623 | 1.03623 | -2.22045e-16 | True |
| X-averaged electrolyte concentration [mol.m-3] | mol.m-3 | 1036.23 | 1036.23 | 0 | True |
| X-averaged electrolyte ohmic losses [V] | V | 3.89228e-06 | 3.89228e-06 | -1.95682e-12 | True |
| X-averaged electrolyte overpotential [V] | V | 1.00988e-05 | 1.00988e-05 | -5.30923e-12 | True |
| X-averaged electrolyte potential [V] | V | -0.0919775 | -0.0919775 | 6.03201e-12 | True |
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
| X-averaged negative electrode ohmic losses [V] | V | -1.07257e-09 | -1.07257e-09 | 7.67658e-17 | True |
| X-averaged negative electrode reaction overpotential [V] | V | -3.7687e-05 | -3.7687e-05 | -8.31345e-12 | True |
| X-averaged negative electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged negative electrolyte concentration [Molar] | Molar | 0.999909 | 0.999909 | 4.15814e-11 | True |
| X-averaged negative electrolyte concentration [mol.m-3] | mol.m-3 | 999.909 | 999.909 | 4.15811e-08 | True |
| X-averaged negative electrolyte potential [V] | V | -0.0919823 | -0.0919823 | 8.3409e-12 | True |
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
| X-averaged positive electrode ohmic losses [V] | V | 1.24687e-06 | 1.24687e-06 | 1.60494e-12 | True |
| X-averaged positive electrode reaction overpotential [V] | V | 2.62145e-06 | 2.62145e-06 | 4.61853e-14 | True |
| X-averaged positive electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged positive electrolyte concentration [Molar] | Molar | 1.00007 | 1.00007 | -4.48452e-11 | True |
| X-averaged positive electrolyte concentration [mol.m-3] | mol.m-3 | 1000.07 | 1000.07 | -4.48448e-08 | True |
| X-averaged positive electrolyte potential [V] | V | -0.0919722 | -0.0919722 | 3.03167e-12 | True |
| X-averaged positive electrolyte transport efficiency | N/A | 0.193895 | 0.193895 | 0 | True |
| X-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged reaction overpotential [V] | V | 4.03085e-05 | 4.03085e-05 | 8.35963e-12 | True |
| X-averaged separator electrolyte concentration [Molar] | Molar | 1.00002 | 1.00002 | 4.43374e-11 | True |
| X-averaged separator electrolyte concentration [mol.m-3] | mol.m-3 | 1000.02 | 1000.02 | 4.43374e-08 | True |
| X-averaged separator electrolyte potential [V] | V | -0.0919758 | -0.0919758 | 8.54115e-12 | True |
| X-averaged separator electrolyte transport efficiency | N/A | 0.322216 | 0.322216 | 0 | True |
| X-averaged solid phase ohmic losses [V] | V | 1.24794e-06 | 1.24794e-06 | 1.60486e-12 | True |

## Termination Analysis

**Primary Reason**: Max cycle time reached
**Completion**: ⚠️ Incomplete

**Termination Counts** (by cause):
- CV Timeout: 0
- CV Taper: 0
- Voltage Limit: 0
- Max Cycle Time: 1

## Generated Artifacts

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260709_173922/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260709_173922/cycle_summary.csv`
- **Full Cycle Degradation Csv**: `scripts/output/aging_cycle_summary_20260709_173922/full_cycle_degradation.csv`
- **Get Effective Resistance Vs Cycle Png**: `scripts/output/experiment_report_20260709_173922_run1/get_effective_resistance_vs_cycle.png`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260709_173922`
- **Soc Based Current Sharing Resistance Proxy Vs Cycle Png**: `scripts/output/experiment_report_20260709_173922_run1/soc_based_current_sharing_resistance_proxy_vs_cycle.png`
