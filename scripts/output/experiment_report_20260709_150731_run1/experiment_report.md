# Experiment Report: run_1

**Generated**: 2026-07-09T15:07:31.424920
**Backend**: PyBaMM DFN (Chen2020)

## Status: ⚠️ WARNING

### Warnings
- Simulation incomplete: 1/100 cycles

## Configuration

| Parameter | Value |
|-----------|-------|
| Charge Voltage Target | 4.190 V |
| Discharge Cutoff | 2.500 V |
| CV Safety Timeout | 43200 s |
| CV Taper Current | 5.0% C |
| Pack Current | 11.40 A |
| Cell A Capacity | 5.00 Ah |
| Cell B Capacity | 4.50 Ah |

## Runtime Statistics

**Wall Time**: 6799.0 s
**Full Cycles**: 1/100 completed
**Events** (Charge/Discharge): 2/200 executed

## Main KPI

| Cycle | Capacity (Ah) | SOH (%) |
|-------|---------------|---------|
| 1 | 9.5000 | 100.00 |

## Current-Sharing Diagnostics

**Metric**: SOC-based current-sharing resistance proxy [Ohm]
**Disclaimer**: This resistance proxy is derived from SOC and used for current-sharing calculations. It is not a direct PyBaMM degradation-resistance metric.

| Cycle | SOC-based current-sharing resistance proxy [Ohm] | get_effective_resistance() [Ohm] |
|-------|--------------------------------------------|------------------------------|
| 1 | 0.034563 | 0.006207 |

### SOC-Based Current-Sharing Proxy Trend Audit

- Baseline used: first_valid_full_cycle_kpi
- Raw first cycle_summary value: 0.039505 Ohm
- First valid full-cycle KPI value: 0.034563 Ohm
- Final full-cycle KPI value: 0.034563 Ohm
- Initial: 0.034563 Ohm
- Final: 0.034563 Ohm
- Delta: 0.000000 Ohm
- Delta vs Initial: 0.00%
- Nondecreasing across cycles: True
- Increasing (final > initial): False
- Warning: Initial nominal/default resistance differs from first solved full-cycle resistance; audit trend uses first valid full-cycle KPI baseline.

### get_effective_resistance() Trend Audit

- Baseline used: first_valid_full_cycle_kpi
- Raw first cycle_summary value: 0.015661 Ohm
- First valid full-cycle KPI value: 0.006207 Ohm
- Final full-cycle KPI value: 0.006207 Ohm
- Initial: 0.006207 Ohm
- Final: 0.006207 Ohm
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
| 1 | Discharge | 4.95% | 3.056V | Discharge end |
| 2 | Charge | 54.37% | 4.012V | Max Cycle Time |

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
- Initial: 4622570189883.58 mΩ
- Final: 4622570165408.08 mΩ
- Growth: -0.0%
**Cell B**:
- Initial: 368.16 mΩ
- Final: 368.42 mΩ
- Growth: +0.1%

**Selected Variables**: 20

### Cell A

Available: 17 | Unavailable: 3

| Variable | Initial | Final | Delta | Status |
|----------|---------|-------|-------|--------|
| Discharge capacity [A.h] | 2.16564 | 2.16564 | -2.29594e-13 | available |
| Throughput capacity [A.h] | 6.83455 | 6.83455 | 2.2915e-13 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75457 | 7.75457 | 1.77636e-15 | available |
| LLI [%] | -2.359e-11 | -2.37037e-11 | -1.13687e-13 | available |
| Loss of lithium inventory [%] | -2.359e-11 | -2.37037e-11 | -1.13687e-13 | available |
| Loss of lithium inventory, including electrolyte [%] | -2.3249e-11 | -2.32205e-11 | 2.84217e-14 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 4.62257e+09 | 4.62257e+09 | -24.4755 | available |
| Local ECM resistance [Ohm] | -240628 | -240604 | 24.4756 | available |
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
| Discharge capacity [A.h] | 2.15053 | 2.14903 | -0.00150042 | available |
| Throughput capacity [A.h] | 6.84228 | 6.84378 | 0.00150042 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75457 | 7.75457 | -3.55271e-15 | available |
| LLI [%] | -3.15481e-12 | -3.18323e-12 | -2.84217e-14 | available |
| Loss of lithium inventory [%] | -3.15481e-12 | -3.18323e-12 | -2.84217e-14 | available |
| Loss of lithium inventory, including electrolyte [%] | -3.19744e-12 | -3.24007e-12 | -4.26326e-14 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 0.368159 | 0.368421 | 0.000261888 | available |
| Local ECM resistance [Ohm] | -0.0325838 | -0.0328247 | -0.000240838 | available |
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
| Battery negative particle concentration overpotential [V] | V | -0.000161579 | -0.000161562 | 1.769e-08 | True |
| Battery particle concentration overpotential [V] | V | 0.000161579 | 0.000161562 | -1.769e-08 | True |
| Battery positive particle concentration overpotential [V] | V | 1.60725e-11 | 1.60583e-11 | -1.42109e-14 | True |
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
| Local ECM resistance [Ohm] | Ohm | -240628 | -240604 | 24.4756 | True |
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
| Loss of lithium inventory [%] | % | -2.359e-11 | -2.37037e-11 | -1.13687e-13 | True |
| Loss of lithium inventory, including electrolyte [%] | % | -2.3249e-11 | -2.32205e-11 | 2.84217e-14 | True |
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
| Negative particle concentration overpotential [V] | V | -0.000161579 | -0.000161562 | 1.769e-08 | True |
| Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Ohmic heating [W] | W | 0 | 0 | 0 | True |
| Ohmic heating per unit electrode-pair area [W.m-2] | W.m-2 | 0 | 0 | 0 | True |
| Particle concentration overpotential [V] | V | 0.000161579 | 0.000161562 | -1.769e-08 | True |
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
| Positive particle concentration overpotential [V] | V | 1.60725e-11 | 1.60583e-11 | -1.42109e-14 | True |
| Resistance [Ohm] | Ohm | 4.62257e+09 | 4.62257e+09 | -24.4755 | True |
| Separator electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Separator electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Separator electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Separator electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Sum of electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of x-averaged negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | -9.45678e-05 | -9.3968e-05 | 5.99839e-07 | True |
| Sum of x-averaged positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | 0.000106573 | 0.00010592 | -6.5359e-07 | True |
| Total lithium in electrolyte [mol] | mol | 0.00536772 | 0.00536772 | 0 | True |
| Total lithium lost from electrolyte [mol] | mol | -2.1684e-17 | -2.1684e-17 | 0 | True |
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
| X-averaged battery concentration overpotential [V] | V | 2.34925e-05 | 2.34908e-05 | -1.6212e-09 | True |
| X-averaged battery electrolyte ohmic losses [V] | V | 1.46042e-05 | 1.46032e-05 | -1.00403e-09 | True |
| X-averaged battery negative reaction overpotential [V] | V | 6.42775e-07 | 6.42704e-07 | -7.09033e-11 | True |
| X-averaged battery negative solid phase ohmic losses [V] | V | 9.36922e-09 | 9.36866e-09 | -5.65932e-13 | True |
| X-averaged battery positive reaction overpotential [V] | V | 2.0961e-12 | 2.089e-12 | -7.10543e-15 | True |
| X-averaged battery positive solid phase ohmic losses [V] | V | -6.70664e-12 | -6.71019e-12 | -3.55271e-15 | True |
| X-averaged battery reaction overpotential [V] | V | -6.42773e-07 | -6.42702e-07 | 7.08962e-11 | True |
| X-averaged battery solid phase ohmic losses [V] | V | -9.37593e-09 | -9.37537e-09 | 5.62379e-13 | True |
| X-averaged concentration overpotential [V] | V | 2.34925e-05 | 2.34908e-05 | -1.6212e-09 | True |
| X-averaged electrolyte concentration [Molar] | Molar | 1.03623 | 1.03623 | 0 | True |
| X-averaged electrolyte concentration [mol.m-3] | mol.m-3 | 1036.23 | 1036.23 | 0 | True |
| X-averaged electrolyte ohmic losses [V] | V | 1.46042e-05 | 1.46032e-05 | -1.00403e-09 | True |
| X-averaged electrolyte overpotential [V] | V | 3.80967e-05 | 3.8094e-05 | -2.62523e-09 | True |
| X-averaged electrolyte potential [V] | V | -0.132377 | -0.132377 | -1.89492e-08 | True |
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
| X-averaged negative electrode ohmic losses [V] | V | 9.36922e-09 | 9.36866e-09 | -5.65932e-13 | True |
| X-averaged negative electrode reaction overpotential [V] | V | 6.42775e-07 | 6.42704e-07 | -7.09033e-11 | True |
| X-averaged negative electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged negative electrolyte concentration [Molar] | Molar | 0.999638 | 0.999638 | 2.49624e-08 | True |
| X-averaged negative electrolyte concentration [mol.m-3] | mol.m-3 | 999.638 | 999.638 | 2.49624e-05 | True |
| X-averaged negative electrolyte potential [V] | V | -0.132396 | -0.132396 | -1.76185e-08 | True |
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
| X-averaged positive electrode ohmic losses [V] | V | -6.70664e-12 | -6.71019e-12 | -3.55271e-15 | True |
| X-averaged positive electrode reaction overpotential [V] | V | 2.0961e-12 | 2.089e-12 | -7.10543e-15 | True |
| X-averaged positive electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged positive electrolyte concentration [Molar] | Molar | 1.00025 | 1.00025 | -1.71775e-08 | True |
| X-averaged positive electrolyte concentration [mol.m-3] | mol.m-3 | 1000.25 | 1000.25 | -1.71775e-05 | True |
| X-averaged positive electrolyte potential [V] | V | -0.132358 | -0.132358 | -2.02437e-08 | True |
| X-averaged positive electrolyte transport efficiency | N/A | 0.193895 | 0.193895 | 0 | True |
| X-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged reaction overpotential [V] | V | -6.42773e-07 | -6.42702e-07 | 7.08962e-11 | True |
| X-averaged separator electrolyte concentration [Molar] | Molar | 1.00025 | 1.00025 | -1.71389e-08 | True |
| X-averaged separator electrolyte concentration [mol.m-3] | mol.m-3 | 1000.25 | 1000.25 | -1.71389e-05 | True |
| X-averaged separator electrolyte potential [V] | V | -0.132358 | -0.132358 | -2.02423e-08 | True |
| X-averaged separator electrolyte transport efficiency | N/A | 0.322216 | 0.322216 | 0 | True |
| X-averaged solid phase ohmic losses [V] | V | -9.37593e-09 | -9.37537e-09 | 5.62379e-13 | True |

#### Cell B

Matched variables: 174 | Available: 113 | Unavailable: 61

| Variable | Units | First | Last | Delta | Available |
|----------|-------|-------|------|-------|-----------|
| Battery negative particle concentration overpotential [V] | V | -0.0118522 | -0.0120106 | -0.00015833 | True |
| Battery particle concentration overpotential [V] | V | 0.113528 | 0.114832 | 0.00130388 | True |
| Battery positive particle concentration overpotential [V] | V | 0.101676 | 0.102822 | 0.00114555 | True |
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
| Local ECM resistance [Ohm] | Ohm | -0.0325838 | -0.0328247 | -0.000240838 | True |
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
| Loss of lithium inventory [%] | % | -3.15481e-12 | -3.18323e-12 | -2.84217e-14 | True |
| Loss of lithium inventory, including electrolyte [%] | % | -3.19744e-12 | -3.24007e-12 | -4.26326e-14 | True |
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
| Negative particle concentration overpotential [V] | V | -0.0118522 | -0.0120106 | -0.00015833 | True |
| Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Ohmic heating [W] | W | 0 | 0 | 0 | True |
| Ohmic heating per unit electrode-pair area [W.m-2] | W.m-2 | 0 | 0 | 0 | True |
| Particle concentration overpotential [V] | V | 0.113528 | 0.114832 | 0.00130388 | True |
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
| Positive particle concentration overpotential [V] | V | 0.101676 | 0.102822 | 0.00114555 | True |
| Resistance [Ohm] | Ohm | 0.368159 | 0.368421 | 0.000261888 | True |
| Separator electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Separator electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Separator electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Separator electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Sum of electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of x-averaged negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | -1.30285e+06 | -1.30285e+06 | 0.0919869 | True |
| Sum of x-averaged positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | 1.46829e+06 | 1.46829e+06 | -0.0642063 | True |
| Total lithium in electrolyte [mol] | mol | 0.00536772 | 0.00536772 | 8.67362e-19 | True |
| Total lithium lost from electrolyte [mol] | mol | -8.67362e-18 | -9.54098e-18 | -8.67362e-19 | True |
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
| X-averaged battery concentration overpotential [V] | V | 0.037415 | 0.0381389 | 0.000723898 | True |
| X-averaged battery electrolyte ohmic losses [V] | V | 0.0458076 | 0.0460969 | 0.000289364 | True |
| X-averaged battery negative reaction overpotential [V] | V | -0.135458 | -0.135917 | -0.000458608 | True |
| X-averaged battery negative solid phase ohmic losses [V] | V | -1.59428e-05 | -1.59372e-05 | 5.58506e-09 | True |
| X-averaged battery positive reaction overpotential [V] | V | 0.023981 | 0.0239281 | -5.28676e-05 | True |
| X-averaged battery positive solid phase ohmic losses [V] | V | 0.0152499 | 0.0152726 | 2.26831e-05 | True |
| X-averaged battery reaction overpotential [V] | V | 0.159439 | 0.159845 | 0.000405741 | True |
| X-averaged battery solid phase ohmic losses [V] | V | 0.0152659 | 0.0152885 | 2.26775e-05 | True |
| X-averaged concentration overpotential [V] | V | 0.037415 | 0.0381389 | 0.000723898 | True |
| X-averaged electrolyte concentration [Molar] | Molar | 1.03623 | 1.03623 | 2.22045e-16 | True |
| X-averaged electrolyte concentration [mol.m-3] | mol.m-3 | 1036.23 | 1036.23 | 0 | True |
| X-averaged electrolyte ohmic losses [V] | V | 0.0458076 | 0.0460969 | 0.000289364 | True |
| X-averaged electrolyte overpotential [V] | V | 0.0832226 | 0.0842359 | 0.00101326 | True |
| X-averaged electrolyte potential [V] | V | 0.0547635 | 0.0558842 | 0.00112073 | True |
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
| X-averaged negative electrode ohmic losses [V] | V | -1.59428e-05 | -1.59372e-05 | 5.58506e-09 | True |
| X-averaged negative electrode reaction overpotential [V] | V | -0.135458 | -0.135917 | -0.000458608 | True |
| X-averaged negative electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged negative electrolyte concentration [Molar] | Molar | 0.534446 | 0.525652 | -0.00879375 | True |
| X-averaged negative electrolyte concentration [mol.m-3] | mol.m-3 | 534.446 | 525.652 | -8.79375 | True |
| X-averaged negative electrolyte potential [V] | V | 0.0148561 | 0.0154823 | 0.000626288 | True |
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
| X-averaged positive electrode ohmic losses [V] | V | 0.0152499 | 0.0152726 | 2.26831e-05 | True |
| X-averaged positive electrode reaction overpotential [V] | V | 0.023981 | 0.0239281 | -5.28676e-05 | True |
| X-averaged positive electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged positive electrolyte concentration [Molar] | Molar | 1.40553 | 1.41314 | 0.00760966 | True |
| X-averaged positive electrolyte concentration [mol.m-3] | mol.m-3 | 1405.53 | 1413.14 | 7.60966 | True |
| X-averaged positive electrolyte potential [V] | V | 0.0980787 | 0.0997182 | 0.00163955 | True |
| X-averaged positive electrolyte transport efficiency | N/A | 0.193895 | 0.193895 | 0 | True |
| X-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged reaction overpotential [V] | V | 0.159439 | 0.159845 | 0.000405741 | True |
| X-averaged separator electrolyte concentration [Molar] | Molar | 0.937187 | 0.936227 | -0.000960172 | True |
| X-averaged separator electrolyte concentration [mol.m-3] | mol.m-3 | 937.187 | 936.227 | -0.960172 | True |
| X-averaged separator electrolyte potential [V] | V | 0.0652209 | 0.0665836 | 0.00136267 | True |
| X-averaged separator electrolyte transport efficiency | N/A | 0.322216 | 0.322216 | 0 | True |
| X-averaged solid phase ohmic losses [V] | V | 0.0152659 | 0.0152885 | 2.26775e-05 | True |

## Termination Analysis

**Primary Reason**: Max cycle time reached
**Completion**: ⚠️ Incomplete

**Termination Counts** (by cause):
- CV Timeout: 0
- CV Taper: 0
- Voltage Limit: 0
- Max Cycle Time: 1

## Generated Artifacts

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260709_150731/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260709_150731/cycle_summary.csv`
- **Full Cycle Degradation Csv**: `scripts/output/aging_cycle_summary_20260709_150731/full_cycle_degradation.csv`
- **Get Effective Resistance Vs Cycle Png**: `scripts/output/experiment_report_20260709_150731_run1/get_effective_resistance_vs_cycle.png`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260709_150731`
- **Soc Based Current Sharing Resistance Proxy Vs Cycle Png**: `scripts/output/experiment_report_20260709_150731_run1/soc_based_current_sharing_resistance_proxy_vs_cycle.png`
