# N8.5 Equalization Physics Visualization Review

## Purpose
Visual review of existing Gate N7 and N8 numerical results.
No new simulations, no new physics, no adapter changes.

## Plot File
`equalization_physics_plots.png`

## Observations by Figure

### Figure 1: Voltage Gap vs Time (N7 A/B/C/D)
- Case A (equal SOC) holds at zero throughout, as expected.
- Case D (100%/20%) starts with the largest gap (~0.71 V) and decreases steadily.
- Case B (100%/80%) starts at ~0.156 V and decreases to ~0.068 V.
- Case C (55%/50%) remains small (~0.047 V) and decreases slowly.
- All mismatch cases show a brief transient spike at t=0 then a smooth descent.
- No crossing or reversal observed in cases B and C.
- Rank order D > B > C > A is preserved at all timesteps.

Note on Case D early transient: the initial spike then rapid partial drop in Cases B and D
reflects PyBaMM DFN dynamics at the first solve step. This is not physical oscillation;
the overall trend is monotonically decreasing.

### Figure 2: Equalization Current vs Time (N7 B/C/D)
- Current magnitude follows the same rank order as voltage gap: D > B > C.
- All cases show decreasing current over time, consistent with voltage gap narrowing.
- No sign flips in the current trace for Cases B and C.
- Case D shows a transient at the first step, then steady decrease.
- As voltage gap approaches a plateau, current also plateaus, consistent with
  the 600 s run not being long enough for full equalization at these Rc values.

### Figure 3: |Ieq| vs Voltage Gap (N7 B/C/D)
- All three cases trace a tight approximately linear relationship.
- The dashed reference line `|ΔV| / Rc_total` with `Rc_total = 0.20 Ω` fits the data closely.
- Data points from B, C, D cluster on the same line, confirming that current magnitude
  is governed by the instantaneous voltage gap and the contact resistance, as expected.
- No nonlinear deviation visible at the scales tested.

### Figure 4: Rc Sensitivity – Initial |Ieq| vs Rc_total (N8 R0/R1/R2)
- Log-log plot shows that the three data points (R2/R0/R1) fall on the
  `|ΔV|/Rc` reference line.
- R2 (Rc_total=0.06 Ω): initial |Ieq| ≈ 2.6 A.
- R0 (Rc_total=0.20 Ω): initial |Ieq| ≈ 0.78 A.
- R1 (Rc_total=1.00 Ω): initial |Ieq| ≈ 0.16 A.
- Scaling is consistent with the inverse relationship `|Ieq| ∝ 1/Rc_total`.

### Figure 5: Vbus Position Shift (N8 R3/R0/R4)
- All three cases use the same Rc_total = 0.20 Ω but with different asymmetry.
- Three curves are clearly separated and maintain their vertical order throughout.
- R3 (RcA > RcB): Vbus is pulled toward Cell B side (lower value ≈ 4.09 V).
- R0 (symmetric): Vbus sits in the middle (≈ 4.11 V).
- R4 (RcA < RcB): Vbus is pulled toward Cell A side (higher value ≈ 4.13 V).
- This matches the analytic prediction `Vbus = (Va*RcB + Vb*RcA)/(RcA + RcB)`.

## Review Questions

**1. Do Voltage Gap and Equalization Current behave as expected?**

Yes. Both decrease over time. Larger initial SOC/voltage mismatch produces larger
initial values in both metrics. Current and voltage gap track each other closely,
consistent with the Ohmic network relationship.

**2. Is there evidence of unstable oscillation?**

No. Brief first-step transients are visible in Cases B and D in Figs 1 and 2 but
these are resolved within one or two timesteps and do not recur. No diverging or
sign-reversing behavior is visible across the 600 s window.

**3. Does contact-resistance scaling visually follow ΔV/R behavior?**

Yes. Figure 4 shows that the three resistance cases fall on the `|ΔV|/Rc` line
in log-log space, confirming the inverse scaling.

**4. Does Vbus move as expected under asymmetric resistance?**

Yes. Figure 5 shows a clear and stable three-way ordering:
`Vbus_R3 < Vbus_R0 < Vbus_R4`, consistent with the weighted midpoint formula.

**5. Do the plots reveal any behavior not obvious from the tables?**

Two observations:
- Fig 3 confirms the linear |Ieq| vs ΔV relationship across three different
  case trajectories simultaneously, which is not visible from individual row summaries.
- Fig 5 makes the Vbus shift magnitude concrete: the R3/R4 spread is about 0.04 V
  relative to R0, which would not have been intuitively apparent from the numeric table alone.

## Verdict

The existing N7/N8 results look like physically plausible equalization behavior
when viewed as time-series and scaling plots.

All five figures confirm expected battery-network equalization physics:
- voltage-driven equalization current
- inverse Rc scaling
- Vbus weighted midpoint behavior
- no unstable oscillation
