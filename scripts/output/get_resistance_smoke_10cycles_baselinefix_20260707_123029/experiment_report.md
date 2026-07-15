# Experiment Report: get_resistance_smoke_10cycles_baselinefix

**Generated**: 2026-07-07T12:30:29.490512
**Backend**: PyBaMM DFN (Chen2020)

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

**Wall Time**: 0.0 s
**Full Cycles**: 10/10 completed
**Events** (Charge/Discharge): 20/20 executed

## Main KPI

| Cycle | Capacity (Ah) | SOH (%) | get_resistance() (Ohm) |
|-------|---------------|---------|-------------------------|
| 1 | 5.7000 | 100.00 | 0.030587 |
| 2 | 5.7000 | 100.00 | 0.030729 |
| 3 | 5.7000 | 100.00 | 0.030634 |
| 4 | 5.7000 | 100.00 | 0.030696 |
| 5 | 5.7000 | 100.00 | 0.030663 |
| 6 | 5.7000 | 100.00 | 0.030679 |
| 7 | 5.7000 | 100.00 | 0.030662 |
| 8 | 5.7000 | 100.00 | 0.030693 |
| 9 | 5.7000 | 100.00 | 0.030659 |
| 10 | 5.7000 | 100.00 | 0.030691 |

## get_resistance() Audit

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

## Metric Validity

- FCC source: nominal_derived
- SOH source: nominal_derived
- Nominal capacity: Static configured nameplate/reference capacity used for placeholder FCC/SOH reporting.
- Throughput capacity: PyBaMM cumulative throughput diagnostic used for observability and trend checks, not physical FCC.
- Degradation diagnostics: PyBaMM model variables queried for LLI/LAM/SEI/resistance observability.
- Resistance proxy: Resistance [Ohm] is a PyBaMM model-derived diagnostic proxy and is not a validated experimental DCIR measurement.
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

## Termination Analysis

**Primary Reason**: cv_safety_timeout: cv_elapsed=1860s > 1800s (V_avg=4.186V, I_avg_abs=0.2834A)
**Completion**: ✅ Normal

**Termination Counts** (by cause):
- CV Timeout: 10
- CV Taper: 0
- Voltage Limit: 10
- Max Cycle Time: 0

## Generated Artifacts

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260707_123029/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260707_123029/cycle_summary.csv`
- **Full Cycle Degradation Csv**: `scripts/output/aging_cycle_summary_20260707_123029/full_cycle_degradation.csv`
- **Full Cycle Degradation Delta Csv**: `scripts/output/aging_cycle_summary_20260707_123029/full_cycle_degradation_delta.csv`
- **Get Resistance Vs Cycle Png**: `scripts/output/get_resistance_smoke_10cycles_baselinefix_20260707_123029/get_resistance_vs_cycle.png`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260707_123029`
