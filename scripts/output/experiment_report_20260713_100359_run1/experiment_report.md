# Experiment Report: run_1

**Generated**: 2026-07-13T10:03:59.107451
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
| Rest After Charge | 600 s |
| Rest After Discharge | 600 s |
| CV Taper Current | 5.0% C |
| Pack Current | 9.90 A |
| Cell A Capacity | 5.00 Ah |
| Cell B Capacity | 4.90 Ah |

## Runtime Statistics

**Wall Time**: 290.9 s
**Full Cycles**: 1/2 completed
**Events** (Charge/Discharge): 2/4 executed

**Rest Intervals**: 1
**Total Rest Time**: 600.0 s

## Rest Diagnostics

**Intervals Captured**: 1
**Total Rest Time**: 600.0 s
**Max |VA-VB| Before Rest**: 0.001677 V
**Max |VA-VB| After Rest**: 0.001645 V
**Max |VA-VB| During Rest**: 0.001678 V

| Event | Direction | Rest Begin (s) | Rest End (s) | Duration (s) | VA Before (V) | VB Before (V) | VA After (V) | VB After (V) | dV Before (V) | dV After (V) | Ipack After (A) | Max abs Ipack Rest (A) | SOC Div Before (%) | SOC Div After (%) |
|-------|-----------|----------------|--------------|--------------|---------------|---------------|--------------|--------------|--------------|-------------|----------------|--------------------|-------------------|------------------|
| 1 | Discharge | 3372.0 | 3972.0 | 600.0 | 3.144995 | 3.146672 | 3.287193 | 3.288838 | -0.001677 | -0.001645 | 0.000000 | 0.000000 | 1.843597 | 1.843597 |

## Main KPI

| Cycle | Capacity (Ah) | SOH (%) |
|-------|---------------|---------|
| 1 | 9.9000 | 100.00 |

## Current-Sharing Diagnostics

**Metric**: SOC-based current-sharing resistance proxy [Ohm]
**Disclaimer**: This resistance proxy is derived from SOC and used for current-sharing calculations. It is not a direct PyBaMM degradation-resistance metric.

| Cycle | SOC-based current-sharing resistance proxy [Ohm] | get_effective_resistance() [Ohm] |
|-------|--------------------------------------------|------------------------------|
| 1 | 0.033926 | 0.006613 |

### SOC-Based Current-Sharing Proxy Trend Audit

- Baseline used: first_valid_full_cycle_kpi
- Raw first cycle_summary value: 0.039378 Ohm
- First valid full-cycle KPI value: 0.033926 Ohm
- Final full-cycle KPI value: 0.033926 Ohm
- Initial: 0.033926 Ohm
- Final: 0.033926 Ohm
- Delta: 0.000000 Ohm
- Delta vs Initial: 0.00%
- Nondecreasing across cycles: True
- Increasing (final > initial): False
- Warning: Initial nominal/default resistance differs from first solved full-cycle resistance; audit trend uses first valid full-cycle KPI baseline.

### get_effective_resistance() Trend Audit

- Baseline used: first_valid_full_cycle_kpi
- Raw first cycle_summary value: 0.016125 Ohm
- First valid full-cycle KPI value: 0.006613 Ohm
- Final full-cycle KPI value: 0.006613 Ohm
- Initial: 0.006613 Ohm
- Final: 0.006613 Ohm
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
| 1 | Discharge | 6.22% | 3.288V | Discharge end |
| 2 | Charge | 60.74% | 4.030V | Max Cycle Time |

**Capacity at end of Full Cycle 1:**
- Pack: 9.900 Ah | Cell A: 5.000 Ah | Cell B: 4.900 Ah
- SOH: 100.0%
- Source: nominal_derived

## Capacity Retention

**Metric Source**: FCC=nominal_derived, SOH=nominal_derived
**Interpretation**: FCC/SOH fields remain nominal-derived placeholders and are not physical degradation SOH.

**Pack FCC Retention**: 100.0%
- Initial: 9.900 Ah
- Final: 9.900 Ah
- Cell A: 100.0%
- Cell B: 100.0%

## Degradation Diagnostics

### Diagnostic Resistance (PyBaMM Variable)

**Cell A**:
- Initial: 5729337913742.03 mΩ
- Final: 5729337913430.80 mΩ
- Growth: -0.0%
**Cell B**:
- Initial: 424.11 mΩ
- Final: 424.24 mΩ
- Growth: +0.0%

**Selected Variables**: 20

### Cell A

Available: 17 | Unavailable: 3

| Variable | Initial | Final | Delta | Status |
|----------|---------|-------|-------|--------|
| Discharge capacity [A.h] | 1.94082 | 1.94082 | -1.87184e-13 | available |
| Throughput capacity [A.h] | 7.33459 | 7.33459 | 1.86517e-13 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75457 | 7.75457 | 3.55271e-15 | available |
| LLI [%] | -2.22258e-11 | -2.21974e-11 | 2.84217e-14 | available |
| Loss of lithium inventory [%] | -2.22258e-11 | -2.21974e-11 | 2.84217e-14 | available |
| Loss of lithium inventory, including electrolyte [%] | -2.16858e-11 | -2.17995e-11 | -1.13687e-13 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 5.72934e+09 | 5.72934e+09 | -0.311233 | available |
| Local ECM resistance [Ohm] | -657.304 | -656.993 | 0.311287 | available |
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
| Discharge capacity [A.h] | 1.93668 | 1.93604 | -0.000633544 | available |
| Throughput capacity [A.h] | 7.33391 | 7.33454 | 0.000633544 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75457 | 7.75457 | 5.32907e-15 | available |
| LLI [%] | -3.97904e-12 | -3.93641e-12 | 4.26326e-14 | available |
| Loss of lithium inventory [%] | -3.97904e-12 | -3.93641e-12 | 4.26326e-14 | available |
| Loss of lithium inventory, including electrolyte [%] | -3.87956e-12 | -3.89377e-12 | -1.42109e-14 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 0.424113 | 0.424242 | 0.000129228 | available |
| Local ECM resistance [Ohm] | -0.0341416 | -0.0342591 | -0.000117551 | available |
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
| Battery negative particle concentration overpotential [V] | V | -2.27637e-09 | -2.2742e-09 | 2.17484e-12 | True |
| Battery particle concentration overpotential [V] | V | 2.28796e-09 | 2.28578e-09 | -2.17662e-12 | True |
| Battery positive particle concentration overpotential [V] | V | 1.15836e-11 | 1.15818e-11 | -1.77636e-15 | True |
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
| Local ECM resistance [Ohm] | Ohm | -657.304 | -656.993 | 0.311287 | True |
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
| Loss of lithium inventory [%] | % | -2.22258e-11 | -2.21974e-11 | 2.84217e-14 | True |
| Loss of lithium inventory, including electrolyte [%] | % | -2.16858e-11 | -2.17995e-11 | -1.13687e-13 | True |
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
| Negative particle concentration overpotential [V] | V | -2.27637e-09 | -2.2742e-09 | 2.17484e-12 | True |
| Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Ohmic heating [W] | W | 0 | 0 | 0 | True |
| Ohmic heating per unit electrode-pair area [W.m-2] | W.m-2 | 0 | 0 | 0 | True |
| Particle concentration overpotential [V] | V | 2.28796e-09 | 2.28578e-09 | -2.17662e-12 | True |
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
| Positive particle concentration overpotential [V] | V | 1.15836e-11 | 1.15818e-11 | -1.77636e-15 | True |
| Resistance [Ohm] | Ohm | 5.72934e+09 | 5.72934e+09 | -0.311233 | True |
| Separator electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Separator electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Separator electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Separator electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Sum of electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of x-averaged negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | -7.64939e-05 | -7.66937e-05 | -1.99849e-07 | True |
| Sum of x-averaged positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | 8.61973e-05 | 8.64249e-05 | 2.27591e-07 | True |
| Total lithium in electrolyte [mol] | mol | 0.00536772 | 0.00536772 | 1.73472e-18 | True |
| Total lithium lost from electrolyte [mol] | mol | -3.20924e-17 | -3.38271e-17 | -1.73472e-18 | True |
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
| X-averaged battery concentration overpotential [V] | V | 2.73417e-07 | 2.73288e-07 | -1.28839e-10 | True |
| X-averaged battery electrolyte ohmic losses [V] | V | 1.67251e-07 | 1.67172e-07 | -7.88254e-11 | True |
| X-averaged battery negative reaction overpotential [V] | V | 1.21184e-12 | 1.15616e-12 | -5.56777e-14 | True |
| X-averaged battery negative solid phase ohmic losses [V] | V | 1.17265e-10 | 1.17209e-10 | -5.59095e-14 | True |
| X-averaged battery positive reaction overpotential [V] | V | 1.69598e-12 | 1.70042e-12 | 4.44089e-15 | True |
| X-averaged battery positive solid phase ohmic losses [V] | V | -3.11839e-12 | -3.11262e-12 | 5.77316e-15 | True |
| X-averaged battery reaction overpotential [V] | V | 4.84141e-13 | 5.44259e-13 | 6.01186e-14 | True |
| X-averaged battery solid phase ohmic losses [V] | V | -1.20383e-10 | -1.20322e-10 | 6.16827e-14 | True |
| X-averaged concentration overpotential [V] | V | 2.73417e-07 | 2.73288e-07 | -1.28839e-10 | True |
| X-averaged electrolyte concentration [Molar] | Molar | 1.03623 | 1.03623 | 2.22045e-16 | True |
| X-averaged electrolyte concentration [mol.m-3] | mol.m-3 | 1036.23 | 1036.23 | -6.82121e-13 | True |
| X-averaged electrolyte ohmic losses [V] | V | 1.67251e-07 | 1.67172e-07 | -7.88254e-11 | True |
| X-averaged electrolyte overpotential [V] | V | 4.40669e-07 | 4.40461e-07 | -2.07664e-10 | True |
| X-averaged electrolyte potential [V] | V | -0.12834 | -0.12834 | -1.07294e-10 | True |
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
| X-averaged negative electrode ohmic losses [V] | V | 1.17265e-10 | 1.17209e-10 | -5.59095e-14 | True |
| X-averaged negative electrode reaction overpotential [V] | V | 1.21184e-12 | 1.15616e-12 | -5.56777e-14 | True |
| X-averaged negative electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged negative electrolyte concentration [Molar] | Molar | 0.999996 | 0.999996 | 1.98451e-09 | True |
| X-averaged negative electrolyte concentration [mol.m-3] | mol.m-3 | 999.996 | 999.996 | 1.98451e-06 | True |
| X-averaged negative electrolyte potential [V] | V | -0.12834 | -0.12834 | -2.05613e-12 | True |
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
| X-averaged positive electrode ohmic losses [V] | V | -3.11839e-12 | -3.11262e-12 | 5.77316e-15 | True |
| X-averaged positive electrode reaction overpotential [V] | V | 1.69598e-12 | 1.70042e-12 | 4.44089e-15 | True |
| X-averaged positive electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged positive electrolyte concentration [Molar] | Molar | 1 | 1 | -1.36759e-09 | True |
| X-averaged positive electrolyte concentration [mol.m-3] | mol.m-3 | 1000 | 1000 | -1.36759e-06 | True |
| X-averaged positive electrolyte potential [V] | V | -0.128339 | -0.128339 | -2.0972e-10 | True |
| X-averaged positive electrolyte transport efficiency | N/A | 0.193895 | 0.193895 | 0 | True |
| X-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged reaction overpotential [V] | V | 4.84141e-13 | 5.44259e-13 | 6.01186e-14 | True |
| X-averaged separator electrolyte concentration [Molar] | Molar | 1 | 1 | -1.35364e-09 | True |
| X-averaged separator electrolyte concentration [mol.m-3] | mol.m-3 | 1000 | 1000 | -1.35364e-06 | True |
| X-averaged separator electrolyte potential [V] | V | -0.128339 | -0.128339 | -2.0919e-10 | True |
| X-averaged separator electrolyte transport efficiency | N/A | 0.322216 | 0.322216 | 0 | True |
| X-averaged solid phase ohmic losses [V] | V | -1.20383e-10 | -1.20322e-10 | 6.16827e-14 | True |

#### Cell B

Matched variables: 174 | Available: 113 | Unavailable: 61

| Variable | Units | First | Last | Delta | Available |
|----------|-------|-------|------|-------|-----------|
| Battery negative particle concentration overpotential [V] | V | -0.0113671 | -0.0114202 | -5.30566e-05 | True |
| Battery particle concentration overpotential [V] | V | 0.103634 | 0.104234 | 0.000599566 | True |
| Battery positive particle concentration overpotential [V] | V | 0.0922672 | 0.0928137 | 0.00054651 | True |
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
| Local ECM resistance [Ohm] | Ohm | -0.0341416 | -0.0342591 | -0.000117551 | True |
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
| Loss of lithium inventory [%] | % | -3.97904e-12 | -3.93641e-12 | 4.26326e-14 | True |
| Loss of lithium inventory, including electrolyte [%] | % | -3.87956e-12 | -3.89377e-12 | -1.42109e-14 | True |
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
| Negative particle concentration overpotential [V] | V | -0.0113671 | -0.0114202 | -5.30566e-05 | True |
| Ohmic heating [W.m-3] | W.m-3 | 0 | 0 | 0 | True |
| Ohmic heating [W] | W | 0 | 0 | 0 | True |
| Ohmic heating per unit electrode-pair area [W.m-2] | W.m-2 | 0 | 0 | 0 | True |
| Particle concentration overpotential [V] | V | 0.103634 | 0.104234 | 0.000599566 | True |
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
| Positive particle concentration overpotential [V] | V | 0.0922672 | 0.0928137 | 0.00054651 | True |
| Resistance [Ohm] | Ohm | 0.424113 | 0.424242 | 0.000129228 | True |
| Separator electrolyte concentration [Molar] | Molar | N/A | N/A | N/A | False |
| Separator electrolyte concentration [mol.m-3] | mol.m-3 | N/A | N/A | N/A | False |
| Separator electrolyte potential [V] | V | N/A | N/A | N/A | False |
| Separator electrolyte transport efficiency | N/A | N/A | N/A | N/A | False |
| Sum of electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | N/A | N/A | N/A | False |
| Sum of x-averaged negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | -1.13142e+06 | -1.13142e+06 | 0.0459302 | True |
| Sum of x-averaged positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | 1.2751e+06 | 1.2751e+06 | -0.0274134 | True |
| Total lithium in electrolyte [mol] | mol | 0.00536772 | 0.00536772 | -8.67362e-19 | True |
| Total lithium lost from electrolyte [mol] | mol | -1.30104e-17 | -1.21431e-17 | 8.67362e-19 | True |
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
| X-averaged battery concentration overpotential [V] | V | 0.03266 | 0.032918 | 0.000257948 | True |
| X-averaged battery electrolyte ohmic losses [V] | V | 0.0400365 | 0.0401718 | 0.000135328 | True |
| X-averaged battery negative reaction overpotential [V] | V | -0.127041 | -0.127223 | -0.000182019 | True |
| X-averaged battery negative solid phase ohmic losses [V] | V | -1.33303e-05 | -1.33298e-05 | 5.12365e-10 | True |
| X-averaged battery positive reaction overpotential [V] | V | 0.0213817 | 0.0213606 | -2.10922e-05 | True |
| X-averaged battery positive solid phase ohmic losses [V] | V | 0.0132347 | 0.0132447 | 9.98319e-06 | True |
| X-averaged battery reaction overpotential [V] | V | 0.148423 | 0.148584 | 0.000160926 | True |
| X-averaged battery solid phase ohmic losses [V] | V | 0.0132481 | 0.013258 | 9.98268e-06 | True |
| X-averaged concentration overpotential [V] | V | 0.03266 | 0.032918 | 0.000257948 | True |
| X-averaged electrolyte concentration [Molar] | Molar | 1.03623 | 1.03623 | 2.22045e-16 | True |
| X-averaged electrolyte concentration [mol.m-3] | mol.m-3 | 1036.23 | 1036.23 | 0 | True |
| X-averaged electrolyte ohmic losses [V] | V | 0.0400365 | 0.0401718 | 0.000135328 | True |
| X-averaged electrolyte overpotential [V] | V | 0.0726965 | 0.0730898 | 0.000393275 | True |
| X-averaged electrolyte potential [V] | V | 0.0451488 | 0.045604 | 0.000455202 | True |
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
| X-averaged negative electrode ohmic losses [V] | V | -1.33303e-05 | -1.33298e-05 | 5.12365e-10 | True |
| X-averaged negative electrode reaction overpotential [V] | V | -0.127041 | -0.127223 | -0.000182019 | True |
| X-averaged negative electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged negative electrolyte concentration [Molar] | Molar | 0.583873 | 0.580049 | -0.00382484 | True |
| X-averaged negative electrolyte concentration [mol.m-3] | mol.m-3 | 583.873 | 580.049 | -3.82484 | True |
| X-averaged negative electrolyte potential [V] | V | 0.0102653 | 0.0105289 | 0.000263617 | True |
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
| X-averaged positive electrode ohmic losses [V] | V | 0.0132347 | 0.0132447 | 9.98319e-06 | True |
| X-averaged positive electrode reaction overpotential [V] | V | 0.0213817 | 0.0213606 | -2.10922e-05 | True |
| X-averaged positive electrode resistance [Ohm.m2] | Ohm.m2 | 0 | 0 | 0 | True |
| X-averaged positive electrolyte concentration [Molar] | Molar | 1.35895 | 1.36222 | 0.00326686 | True |
| X-averaged positive electrolyte concentration [mol.m-3] | mol.m-3 | 1358.95 | 1362.22 | 3.26686 | True |
| X-averaged positive electrolyte potential [V] | V | 0.0829618 | 0.0836187 | 0.000656892 | True |
| X-averaged positive electrolyte transport efficiency | N/A | 0.193895 | 0.193895 | 0 | True |
| X-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0 | 0 | 0 | True |
| X-averaged positive lithium plating thickness [m] | m | 0 | 0 | 0 | True |
| X-averaged reaction overpotential [V] | V | 0.148423 | 0.148584 | 0.000160926 | True |
| X-averaged separator electrolyte concentration [Molar] | Molar | 0.959706 | 0.959482 | -0.0002247 | True |
| X-averaged separator electrolyte concentration [mol.m-3] | mol.m-3 | 959.706 | 959.482 | -0.2247 | True |
| X-averaged separator electrolyte potential [V] | V | 0.0546001 | 0.0551449 | 0.000544806 | True |
| X-averaged separator electrolyte transport efficiency | N/A | 0.322216 | 0.322216 | 0 | True |
| X-averaged solid phase ohmic losses [V] | V | 0.0132481 | 0.013258 | 9.98268e-06 | True |

## Termination Analysis

**Primary Reason**: Max cycle time reached
**Completion**: ⚠️ Incomplete

**Termination Counts** (by cause):
- CV Timeout: 0
- CV Taper: 0
- Voltage Limit: 1
- Max Cycle Time: 1

## Generated Artifacts

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260713_100359/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260713_100359/cycle_summary.csv`
- **Full Cycle Degradation Csv**: `scripts/output/aging_cycle_summary_20260713_100359/full_cycle_degradation.csv`
- **Get Effective Resistance Vs Cycle Png**: `scripts/output/experiment_report_20260713_100359_run1/get_effective_resistance_vs_cycle.png`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260713_100359`
- **Soc Based Current Sharing Resistance Proxy Vs Cycle Png**: `scripts/output/experiment_report_20260713_100359_run1/soc_based_current_sharing_resistance_proxy_vs_cycle.png`
