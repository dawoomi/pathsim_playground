# Experiment Report: run_1

**Generated**: 2026-07-02T17:10:25.986220
**Backend**: PyBaMM DFN (Chen2020)

## Status: ✅ PASS

## Configuration

| Parameter | Value |
|-----------|-------|
| Charge Voltage Target | 4.190 V |
| Discharge Cutoff | 2.500 V |
| CV Safety Timeout | 43200 s |
| CV Taper Current | 5.0% C |
| Pack Current | 12.00 A |
| Cell A Capacity | 5.00 Ah |
| Cell B Capacity | 5.00 Ah |

## Runtime Statistics

**Wall Time**: 307.6 s
**Full Cycles**: 2/2 completed
**Events** (Charge/Discharge): 4/4 executed

## Cycle Summary

### Full Cycle 1

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.82% | 2.500V | Discharge end |
| 2 | Charge | 98.65% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 1:**
- Pack: 10.000 Ah | Cell A: 5.000 Ah | Cell B: 5.000 Ah
- SOH: 100.0%

### Full Cycle 2

| Event | Direction | End SOC | End V | Reason |
|-------|-----------|---------|-------|--------|
| 1 | Discharge | 0.82% | 2.500V | Discharge end |
| 2 | Charge | 98.65% | 4.200V | CV Taper |

**Capacity at end of Full Cycle 2:**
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
- CV Taper: 2
- Voltage Limit: 2
- Max Cycle Time: 0

## Generated Artifacts

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260702_171025/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260702_171025/cycle_summary.csv`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260702_171025`
