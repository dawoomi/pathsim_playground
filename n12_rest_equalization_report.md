# N12 Rest Equalization Excitation Report

## Purpose
Targeted excitation test to intentionally create cell imbalance and observe rest-phase equalization.
This is a diagnostic-only test, not an aging or policy-qualification run.

## Configuration
- Backend: PyBaMM DFN (Chen2020)
- Initial SOC: Cell A = 60%, Cell B = 58%
- Contact resistances: Rc_A = Rc_B = 0.10 ohm
- Mode: Rest-only excitation (Option A)
- Rest duration: 1800 s, dt = 10 s

## Segment Summary
- delta_v_start_mv: +10.579728
- delta_v_end_mv: +6.224476
- abs_delta_v_reduction_mv: +4.355252
- ia_mean_a: +0.041576484
- ib_mean_a: -0.041576484
- ia_peak_abs_a: 0.082029336
- ib_peak_abs_a: 0.082029336
- soc_gap_start_pct: +1.983965
- soc_gap_end_pct: +0.537124
- equalization_direction_consistent: True

## Acceptance Criteria Check
1. Non-zero ΔV at rest start: True
2. |ΔV| reduces during rest: True
3. Rest branch currents non-zero and opposite-signed: True
4. No dominant entry/exit numerical spikes: True

## Interpretation: DFN Relaxation vs Inter-Cell Cross-Charging
Opposite-signed branch currents with near-zero pack current indicate inter-cell cross-charging (circulating equalization current) is present during rest.
- Opposite-sign ratio (Ia*Ib < 0): 1.000
- Near-zero pack current ratio (|Ipack| < 1e-6 A): 1.000
- Max |I_edge| / median |I_rest|: 2.03

## Numerical Health
- max |KCL|: 0.000e+00 A
- max |KVL_A|: 6.787e-10 V
- max |KVL_B|: 6.787e-10 V
- wrapper_err_count: 0

## Verdict
PASS

## Artifacts
- n12_rest_equalization_summary.csv
- n12_rest_equalization_plots.png
- n12_rest_equalization_report.md
