# Experiment Report: run_1

**Generated**: 2026-07-06T13:27:39.909039
**Backend**: PyBaMM DFN (Chen2020)

## Status: ✅ PASS

## Configuration

| Parameter | Value |
|-----------|-------|
| Charge Voltage Target | 4.190 V |
| Discharge Cutoff | 2.500 V |
| CV Safety Timeout | 43200 s |
| CV Taper Current | 5.0% C |
| Pack Current | 15.00 A |
| Cell A Capacity | 5.00 Ah |
| Cell B Capacity | 5.00 Ah |

## Runtime Statistics

**Wall Time**: 1077.8 s
**Full Cycles**: 10/10 completed
**Events** (Charge/Discharge): 20/20 executed

## Cycle Summary

### Full Cycle 1

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 1.89% | 2.500V | Discharge end |
| 2 | Charge | 96.68% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 1:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 2

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 1.88% | 2.500V | Discharge end |
| 2 | Charge | 96.68% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 2:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 3

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 1.88% | 2.500V | Discharge end |
| 2 | Charge | 96.68% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 3:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 4

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 1.88% | 2.500V | Discharge end |
| 2 | Charge | 96.68% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 4:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 5

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 1.88% | 2.500V | Discharge end |
| 2 | Charge | 96.68% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 5:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 6

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 1.88% | 2.500V | Discharge end |
| 2 | Charge | 96.68% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 6:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 7

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 1.88% | 2.500V | Discharge end |
| 2 | Charge | 96.68% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 7:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 8

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 1.88% | 2.500V | Discharge end |
| 2 | Charge | 96.68% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 8:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 9

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 1.88% | 2.500V | Discharge end |
| 2 | Charge | 96.68% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 9:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%
- Source: nominal_derived

### Full Cycle 10

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 1.88% | 2.500V | Discharge end |
| 2 | Charge | 96.68% | 4.200V | CV Taper |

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
- Initial: 5562.23 mΩ
- Final: 5562.91 mΩ
- Growth: +0.0%

**Cell B**:
- Initial: 5562.23 mΩ
- Final: 5562.91 mΩ
- Growth: +0.0%

## Degradation Diagnostics

**Selected Variables**: 20

### Cell A

Available: 17 | Unavailable: 3

| Variable | Initial | Final | Delta | Status |
|----------|---------|-------|-------|--------|
| Discharge capacity [A.h] | 0.161371 | 0.161164 | -0.000206896 | available |
| Throughput capacity [A.h] | 94.957 | 94.9572 | 0.000206896 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75457 | 7.75457 | 0 | available |
| LLI [%] | -8.05755e-11 | -8.05471e-11 | 2.84217e-14 | available |
| Loss of lithium inventory [%] | -8.05755e-11 | -8.05471e-11 | 2.84217e-14 | available |
| Loss of lithium inventory, including electrolyte [%] | -7.9055e-11 | -7.90124e-11 | 4.26326e-14 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 5.56223 | 5.56291 | 0.000684567 | available |
| Local ECM resistance [Ohm] | -0.0715747 | -0.0721832 | -0.00060847 | available |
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
| Discharge capacity [A.h] | 0.161371 | 0.161164 | -0.000206896 | available |
| Throughput capacity [A.h] | 94.957 | 94.9572 | 0.000206896 | available |
| Negative electrode capacity [A.h] | 5.82762 | 5.82762 | 0 | available |
| Positive electrode capacity [A.h] | 8.73232 | 8.73232 | 0 | available |
| Total lithium capacity [A.h] | 7.75457 | 7.75457 | 0 | available |
| LLI [%] | -8.05755e-11 | -8.05471e-11 | 2.84217e-14 | available |
| Loss of lithium inventory [%] | -8.05755e-11 | -8.05471e-11 | 2.84217e-14 | available |
| Loss of lithium inventory, including electrolyte [%] | -7.9055e-11 | -7.90124e-11 | 4.26326e-14 | available |
| LAM_ne [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| LAM_pe [%] | 0 | 0 | 0 | available |
| Loss of active material in negative electrode [%] | 2.84217e-14 | 2.84217e-14 | 0 | available |
| Loss of active material in positive electrode [%] | 0 | 0 | 0 | available |
| Loss of capacity to negative SEI [A.h] | 0 | 0 | 0 | available |
| Negative SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Positive SEI thickness [m] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Negative electrode SEI interfacial current density [A.m-2] | N/A | N/A | N/A | Variable is not scalar-valued or cannot be converted to float |
| Resistance [Ohm] | 5.56223 | 5.56291 | 0.000684567 | available |
| Local ECM resistance [Ohm] | -0.0715747 | -0.0721832 | -0.00060847 | available |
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

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260706_132739/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260706_132739/cycle_summary.csv`
- **Full Cycle Degradation Csv**: `scripts/output/aging_cycle_summary_20260706_132739/full_cycle_degradation.csv`
- **Full Cycle Degradation Delta Csv**: `scripts/output/aging_cycle_summary_20260706_132739/full_cycle_degradation_delta.csv`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260706_132739`
