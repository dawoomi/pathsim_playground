# effective_resistance_provenance_audit

## Goal
Determine what drives movement of get_effective_resistance using existing artifacts only.

## Artifacts and Alignment
Analyzed two existing artifacts that contain both effective resistance and full-cycle degradation traces:
1. scripts/output/aging_cycle_summary_20260707_142601
2. scripts/output/aging_cycle_summary_20260707_142653

Data alignment:
- Use charge rows from cycle_summary.csv as full-cycle endpoints.
- Map charge rows to full_cycle index (1..N).
- Merge with full_cycle_degradation.csv by full_cycle.

Compared variables:
- Effective resistance: pack_get_effective_resistance_ohm
- SOC: average of end_soc_a_pct and end_soc_b_pct
- Voltage: average of end_va_v and end_vb_v
- Current: parsed I_avg_abs from termination_reason
- LLI: lli_pct
- LAM_ne: lam_ne_pct
- LAM_pe: lam_pe_pct
- SEI capacity loss: sei_capacity_loss_ah
- Throughput: throughput_capacity_ah

## Quantitative Results

### Case A: aging_cycle_summary_20260707_142601 (N=10 full cycles)
- Effective resistance behavior:
  - first = 0.022702919578708
  - last = 0.0217537656107972
  - delta = -0.0009491539679108013
  - span = 0.0015012806972159003
  - monotonic increasing = False
  - monotonic decreasing = False
  - first-difference sign changes = 6

- Correlation with operating-point variables:
  - corr(reff, SOC) = 0.9764371683610837
  - corr(reff, Voltage) = 0.9987163977160632
  - corr(reff, Current) = -0.9986935793271597

- Correlation with degradation variables:
  - corr(reff, LLI) = -0.2474419804489311
  - corr(reff, LAM_ne) = -0.24744392161741374
  - corr(reff, LAM_pe) = NaN (near-constant)
  - corr(reff, SEI loss) = -0.2474439216224965
  - corr(reff, Throughput) = -0.24712649715094723

- Explanatory power (linear R^2):
  - SOC only: 0.9534295437570135
  - SOC + Voltage + Current: 0.9978542076023657
  - SOC + Voltage + Current + LLI/LAM/SEI: 0.9999970836798562
  - delta R^2 (SOC+V+I - SOC) = 0.04442466384535215

### Case B: aging_cycle_summary_20260707_142653 (N=10 full cycles)
- Effective resistance behavior:
  - first = 0.0225557059296858
  - last = 0.021629650214268
  - delta = -0.0009260557154177999
  - span = 0.001346766324408201
  - monotonic increasing = False
  - monotonic decreasing = False
  - first-difference sign changes = 7

- Correlation with operating-point variables:
  - corr(reff, SOC) = 0.9633682389207265
  - corr(reff, Voltage) = 0.9999898602398135
  - corr(reff, Current) = -0.9999863675827865

- Correlation with degradation variables:
  - corr(reff, LLI) = 0.3661771887396524
  - corr(reff, LAM_ne) = NaN (near-constant)
  - corr(reff, LAM_pe) = NaN (constant)
  - corr(reff, SEI loss) = NaN (constant)
  - corr(reff, Throughput) = -0.3537589295904065

- Explanatory power (linear R^2):
  - SOC only: 0.9280783637612232
  - SOC + Voltage + Current: 0.9999945384310899
  - SOC + Voltage + Current + LLI/LAM/SEI: 0.9999952708100357
  - delta R^2 (SOC+V+I - SOC) = 0.07191617466986666

## Answers to Requested Questions

1. Is effective resistance primarily SOC-driven?
- Partly, but not purely SOC-only.
- Evidence: strong SOC correlation in both cases (r about 0.96 to 0.98), but adding voltage and current materially increases R^2 (about +0.044 to +0.072).

2. Is effective resistance primarily operating-point-driven?
- Yes, based on existing artifacts.
- Evidence: near-perfect correlations with voltage and current (|r| about 0.999), and major gain in explanatory power when voltage/current are added to SOC.

3. Is effective resistance degradation-aware?
- Not supported as a primary degradation-aware signal from current evidence.
- Evidence: weak/inconsistent degradation correlations (LLI from -0.247 to +0.366), and LAM/SEI often near-constant leading to non-informative NaN correlations.

4. Does effective resistance provide information not already contained in SOC?
- Yes.
- Evidence: SOC-only R^2 is lower than SOC+Voltage+Current in both cases, showing additional information from operating-point state beyond SOC.

## Final Provenance Classification
Primary driver: Operating point (voltage/current + SOC), not clear degradation progression.

Judgment:
- Effective resistance is best interpreted as an operating-point-sensitive electrical diagnostic with SOC dependence.
- It is not yet validated as a robust degradation-aware metric from the analyzed artifacts.
