# Experiment Report: diagnostics_preview

**Generated**: 2026-07-06T09:38:53.644715
**Backend**: PyBaMM DFN (Chen2020)

## Status: ✅ PASS

## Configuration

| Parameter | Value |
|-----------|-------|
| Charge Voltage Target | 4.150 V |
| Discharge Cutoff | 2.500 V |
| CV Safety Timeout | 43200 s |
| CV Taper Current | 5.0% C |
| Pack Current | 2.00 A |
| Cell A Capacity | 3.00 Ah |
| Cell B Capacity | 2.70 Ah |

## Runtime Statistics

**Wall Time**: 0.0 s
**Full Cycles**: 4/4 completed
**Events** (Charge/Discharge): 8/8 executed

## Cycle Summary

### Full Cycle 1

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 13.41% | 3.709V | Discharge end |
| 2 | Charge | 89.55% | 4.153V | Charge end |

**Capacity at end of Full Cycle 1:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 2

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 13.93% | 3.712V | Discharge end |
| 2 | Charge | 89.51% | 4.153V | Charge end |

**Capacity at end of Full Cycle 2:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 3

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 13.89% | 3.712V | Discharge end |
| 2 | Charge | 89.86% | 4.154V | Charge end |

**Capacity at end of Full Cycle 3:**
- Pack: 5.700 Ah | Cell A: 3.000 Ah | Cell B: 2.700 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 4

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 13.65% | 3.711V | Discharge end |
| 2 | Charge | 89.71% | 4.154V | Charge end |

**Capacity at end of Full Cycle 4:**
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

## Resistance Growth

**Cell A**:
- Initial: 6355.47 mΩ
- Final: 6371.75 mΩ
- Growth: +0.3%

**Cell B**:
- Initial: 6376.54 mΩ
- Final: 6392.76 mΩ
- Growth: +0.3%

## Degradation Diagnostics

**Selected Variables**: 20

### Cell A

Available: 17 | Unavailable: 3

| Variable | Initial | Final | Delta | Status |
|----------|---------|-------|-------|--------|
| Discharge capacity [A.h] | 0.274365 | 0.2635 | -0.0108651 | available |
| Throughput capacity [A.h] | 17.6369 | 17.6478 | 0.0108651 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75432 | 7.75432 | 1.06581e-14 | available |
| LLI [%] | 0.00330186 | 0.00330186 | -2.84217e-14 | available |
| Loss of lithium inventory [%] | 0.00330186 | 0.00330186 | -2.84217e-14 | available |
| Loss of lithium inventory, including electrolyte [%] | 0.00324061 | 0.00324061 | -9.9476e-14 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 6.35547 | 6.37175 | 0.0162791 | available |
| Local ECM resistance [Ohm] | -0.0479774 | -0.0618212 | -0.0138438 | available |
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
| Discharge capacity [A.h] | 0.275218 | 0.26439 | -0.0108285 | available |
| Throughput capacity [A.h] | 17.4135 | 17.4243 | 0.0108285 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75432 | 7.75432 | 1.59872e-14 | available |
| LLI [%] | 0.00332766 | 0.00332766 | -1.13687e-13 | available |
| Loss of lithium inventory [%] | 0.00332766 | 0.00332766 | -1.13687e-13 | available |
| Loss of lithium inventory, including electrolyte [%] | 0.00326593 | 0.00326593 | -1.42109e-13 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 6.37654 | 6.39276 | 0.0162226 | available |
| Local ECM resistance [Ohm] | -0.0479248 | -0.0617242 | -0.0137994 | available |
| X-averaged negative electrode resistance [Ohm.m2] | 0 | 0 | 0 | available |
| X-averaged positive electrode resistance [Ohm.m2] | 0 | 0 | 0 | available |

Unavailable reasons:
- Negative SEI thickness [m]: Variable is not scalar-valued or cannot be converted to float
- Positive SEI thickness [m]: Variable is not scalar-valued or cannot be converted to float
- Negative electrode SEI interfacial current density [A.m-2]: Variable is not scalar-valued or cannot be converted to float

## Termination Analysis

**Primary Reason**: 
**Completion**: ✅ Normal

**Termination Counts** (by cause):
- CV Timeout: 0
- CV Taper: 0
- Voltage Limit: 0
- Max Cycle Time: 0

## Generated Artifacts

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260706_093848/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260706_093848/cycle_summary.csv`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260706_093848`
