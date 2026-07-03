# Experiment Report: run_1

**Generated**: 2026-07-02T16:07:25.234135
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

**Wall Time**: 3503.0 s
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

### Full Cycle 2

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 2:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%

### Full Cycle 3

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 3:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%

### Full Cycle 4

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 4:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%

### Full Cycle 5

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 5:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%

### Full Cycle 6

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 6:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%

### Full Cycle 7

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 7:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%

### Full Cycle 8

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 8:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%

### Full Cycle 9

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 9:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%

### Full Cycle 10

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.16% | 2.500V | Discharge end |
| 2 | Charge | 98.89% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 10:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%

## Capacity Retention

**Pack FCC Retention**: 100.0%
- Initial: 10.000 Ah
- Final: 10.000 Ah
- Cell A: 100.0%
- Cell B: 100.0%

## Resistance Growth

*No resistance data available*

## Termination Analysis

**Primary Reason**: cv_taper_current: V_avg=4.200V >= 4.19V AND I_avg_abs=0.0040A <= 0.2500A
**Completion**: ✅ Normal

**Termination Counts** (by cause):
- CV Timeout: 0
- CV Taper: 10
- Voltage Limit: 10
- Max Cycle Time: 0

## Generated Artifacts

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260702_160725/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260702_160725/cycle_summary.csv`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260702_160725`
