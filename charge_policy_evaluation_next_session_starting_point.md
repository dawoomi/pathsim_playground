# Charge Policy Evaluation - Next Session Starting Point

## 1. Current Architecture State
- Ownership Contract:
  - Simulator owns orchestration, phase transitions, command routing, termination arbitration, and safety decisions.
  - PyBaMM owns electrochemical state evolution and voltage/current response.
- CCCV State Machine:
  - Stage 2: CC->CV transition and CV latch handling.
  - Stage 4: termination candidate evaluation (including taper and safety).
  - Stage 5: arbitration of termination reason.
  - Stage 6: apply result (continue/break cycle).
- Stage 3 Charge Policy Interface:
  - Stage 3 now supports policy-driven target generation.
  - Existing ramp logic and per-cell adjustment chain remain active after target generation.
- Policy Registry:
  - Registered policies: linear_cccv, power_cccv, quadratic_cccv.
  - Metadata includes policy_capabilities, required_signals, optional_signals.

## 2. Validated Findings
- Per-cell limiter is not root cause of the recurring target regeneration pattern.
- dt reduction alone does not achieve taper termination.
- Proportional target shape is identified as the primary contributor to large target swings near CV target.
- Ramp logic reduces symptom severity (swing magnitude) but does not eliminate target regeneration.

## 3. Current Policy Comparison Summary
- Linear:
  - Highest oscillation among tested target laws.
  - Did not reach taper termination.
  - Terminated by cv_safety_timeout.
- Power (gamma=1.5):
  - Slightly improved oscillation and voltage stability vs linear.
  - Did not reach taper termination.
  - Terminated by cv_safety_timeout.
- Quadratic (gamma=2):
  - Best improvement among tested policies (lower oscillation and lower final current).
  - Did not reach taper termination.
  - Terminated by cv_safety_timeout.

## 4. Open Questions
- Why taper termination is still not reached under current CV duration and plant response?
- Is target-law shape change alone sufficient to reach cv_taper_current in this setup?
- What remaining interaction with plant response (electrochemical lag/dynamics) blocks final taper progression?

## 5. Recommended Next Experiments
- Linear vs Power vs Quadratic evaluation under identical conditions.
- Final-current comparison across policies at CV end.
- CV-duration comparison to assess approach toward taper criterion.
- Focused taper termination investigation (candidate/threshold timing and approach behavior).

## 6. Not Yet Solved (Explicit)
- cv_taper_current termination is not yet achieved in the tested scenarios.
- Remaining oscillation/regeneration behavior is reduced but not eliminated.
- Root-cause split between target-law shape and residual plant interaction is not fully closed quantitatively.
- A policy configuration that consistently reaches taper termination has not yet been validated.
