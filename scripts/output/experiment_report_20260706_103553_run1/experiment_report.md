# Experiment Report: run_1

**Generated**: 2026-07-06T10:35:53.063753
**Backend**: PyBaMM DFN (Chen2020)

## Status: ✅ PASS

## Configuration

| Parameter | Value |
|-----------|-------|
| Charge Voltage Target | 4.190 V |
| Discharge Cutoff | 2.500 V |
| CV Safety Timeout | 43200 s |
| CV Taper Current | 5.0% C |
| Pack Current | 10.00 A |
| Cell A Capacity | 5.00 Ah |
| Cell B Capacity | 5.00 Ah |

## Runtime Statistics

**Wall Time**: 1593.5 s
**Full Cycles**: 10/10 completed
**Events** (Charge/Discharge): 20/20 executed

## Cycle Summary

### Full Cycle 1

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.17% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 1:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 2

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 2:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 3

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 3:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 4

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 4:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 5

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 5:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 6

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 6:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 7

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 7:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 8

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 8:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 9

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 9:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 10

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 10:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

## Capacity Retention

**Metric Source**: FCC=nominal_derived, SOH=nominal_derived
**Interpretation**: FCC/SOH fields remain nominal-derived placeholders and are not physical degradation SOH.

**Pack FCC Retention**: 100.0%
- Initial: 10.000 Ah
- Final: 10.000 Ah
- Cell A: 100.0%
- Cell B: 100.0%

## Resistance Growth

**Cell A**:
- Initial: 16469.91 mΩ
- Final: 16470.59 mΩ
- Growth: +0.0%

**Cell B**:
- Initial: 16469.91 mΩ
- Final: 16470.59 mΩ
- Growth: +0.0%

## Degradation Diagnostics

**Selected Variables**: 20

### Cell A

Available: 17 | Unavailable: 3

| Variable | Initial | Final | Delta | Status |
|----------|---------|-------|-------|--------|
| Discharge capacity [A.h] | 0.0507754 | 0.050709 | -6.64112e-05 | available |
| Throughput capacity [A.h] | 98.7717 | 98.7718 | 6.64112e-05 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75457 | 7.75457 | 3.55271e-15 | available |
| LLI [%] | -1.23606e-10 | -1.2362e-10 | -1.42109e-14 | available |
| Loss of lithium inventory [%] | -1.23606e-10 | -1.2362e-10 | -1.42109e-14 | available |
| Loss of lithium inventory, including electrolyte [%] | -1.21275e-10 | -1.21219e-10 | 5.68434e-14 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 16.4699 | 16.4706 | 0.00067415 | available |
| Local ECM resistance [Ohm] | -0.0770318 | -0.0776163 | -0.000584481 | available |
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
| Discharge capacity [A.h] | 0.0507754 | 0.050709 | -6.64112e-05 | available |
| Throughput capacity [A.h] | 98.7717 | 98.7718 | 6.64112e-05 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75457 | 7.75457 | 3.55271e-15 | available |
| LLI [%] | -1.23606e-10 | -1.2362e-10 | -1.42109e-14 | available |
| Loss of lithium inventory [%] | -1.23606e-10 | -1.2362e-10 | -1.42109e-14 | available |
| Loss of lithium inventory, including electrolyte [%] | -1.21275e-10 | -1.21219e-10 | 5.68434e-14 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 16.4699 | 16.4706 | 0.00067415 | available |
| Local ECM resistance [Ohm] | -0.0770318 | -0.0776163 | -0.000584481 | available |
| X-averaged negative electrode resistance [Ohm.m2] | 0 | 0 | 0 | available |
| X-averaged positive electrode resistance [Ohm.m2] | 0 | 0 | 0 | available |

Unavailable reasons:
- Negative SEI thickness [m]: Variable is not scalar-valued or cannot be converted to float
- Positive SEI thickness [m]: Variable is not scalar-valued or cannot be converted to float
- Negative electrode SEI interfacial current density [A.m-2]: Variable is not scalar-valued or cannot be converted to float

## Termination Analysis

**Primary Reason**: cv_taper_current: V_avg=4.200V >= 4.19V AND I_avg_abs=0.0040A <= 0.2500A
**Completion**: ✅ Normal

**Termination Counts** (by cause):
- CV Timeout: 0
- CV Taper: 10
- Voltage Limit: 10
- Max Cycle Time: 0

## Generated Artifacts

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260706_103553/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260706_103553/cycle_summary.csv`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260706_103553`
