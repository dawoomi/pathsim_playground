# CCCV Architecture Review (PyBaMM Reference vs Current Implementation)

Scope: architecture review only. No production code changes.
Reference reviewed: https://github.com/pybamm-team/PyBaMM/blob/main/examples/scripts/experimental_protocols/cccv.py

## 1) How PyBaMM Implements CCCV Conceptually

PyBaMM expresses CCCV as protocol steps, not as a hand-built per-timestep voltage-to-current controller.

Representative sequence in the reference script:
- "Charge at 5 A until 4.2 V"
- "Hold at 4.2 V until 10 mA"

Conceptual behavior:
- CC stage: fixed charging current until voltage event is hit.
- CV stage: voltage is constrained to a hold value.
- End of charge: terminate when current naturally tapers below threshold.

Architecturally, this means:
- The model/solver handles internal dynamics under an explicit protocol definition.
- The user-level logic defines phase boundaries and end criteria, not low-level bang-bang control laws.

## 2) Where Current Charging State Machine Differs

Current implementation in [simulation_engine.py](simulation_engine.py):
- CV entry is phase-latched by v_max >= target (good direction).
- But CV current is computed each timestep from instantaneous voltage error by a stateless proportional law in [_calculate_cv_charge_current](simulation_engine.py#L71):
  - voltage_error = target - v_avg
  - ratio = voltage_error / margin
  - i_cv = 0 if ratio <= 0 else |I_cc| * min(1, ratio)
  - floor at min current
- This command is then passed through per-cell limiter and written as source current in [simulation_engine.py](simulation_engine.py#L370).

Observed outcome from diagnostics:
- CV current alternates between near-zero and full 1C-equivalent current.
- v_avg alternates between around 4.07 V and around 4.20 V.
- Charge ends by safety max voltage, not taper termination.

This is behaviorally different from PyBaMM CCCV philosophy, where CV is a hold stage with natural taper to threshold.

## 3) Controller Parts Unnecessary Under PyBaMM-Style CCCV Philosophy

If aligned to PyBaMM-style CCCV architecture, the following are not essential as primary logic:
- Stateless voltage-error-to-current remap that can saturate directly from minimum to full CC every step.
- Repeated hard remapping of CV current from instantaneous post-step voltage without state continuity.
- Using safety-triggered terminal events as de facto normal completion path for charge.

What remains essential:
- Clear phase machine: CC -> CV -> taper-current termination.
- Safety voltage cutoff as protective fallback only.
- Existing chemistry/model parameters unchanged.

## 4) Proposed Minimal Architecture for This Simulator (PyBaMM Philosophy)

Keep current simulator structure, but align control architecture to protocol semantics:

- Phase 1 (CC):
  - Apply fixed charge current magnitude until CV entry condition (target voltage reached).

- Phase 2 (CV hold):
  - Maintain voltage near target using a stateful command variable (not recomputed as a fresh saturated value each step).
  - Enforce continuity/rate limit so current cannot jump back to full CC in a single step.

- End condition (normal success):
  - terminate by taper current threshold at/near target voltage.

- Safety condition (fallback only):
  - retain max-cell voltage termination exactly as protective abort.

Minimal architecture principle:
- Phase semantics are first-class (CC, CV, taper end).
- Per-step controller updates are constrained by phase state and prior command.
- Safety logic remains separate from normal completion logic.

## 5) Recommended Migration Plan from Current Implementation

Step A: Freeze interfaces and invariants
- Keep Chen2020 parameters and existing safety termination behavior unchanged.
- Keep result structure and cycle metadata unchanged.

Step B: Refactor by semantics (no numeric retuning yet)
- Isolate CC/CV state machine contract:
  - explicit CV entry condition
  - explicit normal CV exit (taper)
  - explicit safety exits
- Introduce one controller state variable for CV command continuity.

Step C: Replace stateless saturated remap with stateful CV hold update
- Remove direct per-step full-range remap from instantaneous error as primary command rule.
- Use bounded incremental update from previous CV command.
- Keep per-cell current-sharing/safety limiter as secondary protection.

Step D: Validation gates (must all pass)
- v_avg stays near CHARGE_VOLTAGE_TARGET during CV (not oscillating to model upper bound).
- i_avg_abs trends downward over CV.
- termination reason is cv_taper_current in nominal case.
- termination current is near taper threshold.
- safety max-cell termination is not reached in nominal CCCV test.

Step E: Regression checks
- Confirm previous multi-cycle stability fix (B2 lifecycle transition) still holds.
- Confirm discharge behavior unchanged.
- Confirm no new dependency on tuned magic voltages.

---

Summary:
- PyBaMM CCCV is protocol-first (CC until voltage, hold voltage, terminate on taper current).
- Current implementation is still controller-law-first with stateless saturated remap, which explains bang-bang behavior.
- The minimal migration is architectural: keep your phase/safety framework, but make CV hold stateful and taper-termination-centric.
