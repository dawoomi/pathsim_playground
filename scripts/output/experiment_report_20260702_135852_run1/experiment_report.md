# Experiment Report: run_1

**Generated**: 2026-07-02T13:58:52.608779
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

**Wall Time**: 369.4 s
**Cycles**: 2/2 completed
**Events**: 4/4 executed

## Capacity Retention

*No capacity data available*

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

- **Aging Summary Json**: `scripts/output/aging_cycle_summary_20260702_135852/aging_summary.json`
- **Cycle Summary Csv**: `scripts/output/aging_cycle_summary_20260702_135852/cycle_summary.csv`
- **Output Dir**: `scripts/output/aging_cycle_summary_20260702_135852`
