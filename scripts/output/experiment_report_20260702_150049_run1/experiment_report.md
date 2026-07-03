# Experiment Report: run_1

**Generated**: 2026-07-02T15:00:49.993315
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

**Wall Time**: 992.6 s
**Cycles**: 6/6 completed
**Events**: 12/12 executed

## Cycle Summary

| Cycle | Direction | End SOC (avg) | End Voltage (avg) | Termination Reason |
|-------|-----------|---------------|-------------------|-------------------|
| 1 | Discharge | 0.17% | 2.500V | Cycle 1 (Discharge) |
| 2 | Charge | 98.89% | 4.200V | Cycle 2 (Charge) |
| 3 | Discharge | 0.16% | 2.500V | Cycle 3 (Discharge) |
| 4 | Charge | 98.89% | 4.200V | Cycle 4 (Charge) |
| 5 | Discharge | 0.16% | 2.500V | Cycle 5 (Discharge) |
| 6 | Charge | 98.89% | 4.200V | Cycle 6 (Charge) |
| 7 | Discharge | 0.16% | 2.500V | Cycle 7 (Discharge) |
| 8 | Charge | 98.89% | 4.200V | Cycle 8 (Charge) |
| 9 | Discharge | 0.16% | 2.500V | Cycle 9 (Discharge) |
| 10 | Charge | 98.89% | 4.200V | Cycle 10 (Charge) |
| 11 | Discharge | 0.16% | 2.500V | Cycle 11 (Discharge) |
| 12 | Charge | 98.89% | 4.200V | Cycle 12 (Charge) |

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
- CV Taper: 6
- Voltage Limit: 6
- Max Cycle Time: 0

## Generated Artifacts

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260702_150049/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260702_150049/cycle_summary.csv`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260702_150049`
