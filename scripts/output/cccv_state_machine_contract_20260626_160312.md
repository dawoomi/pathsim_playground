# CCCV State-Machine Contract (One-Page)

Scope: design contract only. No production code changes.
Purpose: define the minimal CCCV behavior boundary before implementation.

## System Boundary

- Simulator owns pack-level orchestration, multi-cell coupling, and safety aggregation.
- PyBaMM owns cell electrochemical state evolution and protocol-consistent CCCV physics behavior.

## Canonical States

### 1) CC State (Constant Current Charge)

1. Entry condition
- Charge cycle starts.
- Or transition from rest/discharge into charging workflow.

2. Exit condition
- Transition to CV when max cell voltage reaches charge target:
  - v_max >= CHARGE_VOLTAGE_TARGET
- Safety termination takes precedence if safety condition is hit.

3. Required inputs
- pack current command magnitude (I_cc)
- per-cell measured voltage (v_a, v_b)
- time step (dt)
- charge target voltage (CHARGE_VOLTAGE_TARGET)
- safety max cell voltage (SAFETY_MAX_CELL_V)

4. Required outputs
- applied pack current command for this step
- state label = CC
- transition event flag (cc_to_cv)
- telemetry: time, v_a, v_b, v_avg, v_max, i_a, i_b, i_pack

5. Ownership (Simulator vs PyBaMM)
- Simulator:
  - state machine phase tracking (CC active)
  - pack current routing and current sharing
  - transition decision cc_to_cv from pack/cell voltages
- PyBaMM:
  - per-cell response to current (voltage, internal states, degradation states)

---

### 2) CV State (Constant Voltage Hold)

1. Entry condition
- From CC when v_max >= CHARGE_VOLTAGE_TARGET.
- CV is latched until termination.

2. Exit condition
- Normal success: taper-current termination condition satisfied.
- Or safety termination condition satisfied.

3. Required inputs
- per-cell measured voltage (v_a, v_b)
- per-cell/pack measured current (i_a, i_b, i_pack)
- charge target voltage (CHARGE_VOLTAGE_TARGET)
- taper threshold current (I_taper)
- safety max cell voltage (SAFETY_MAX_CELL_V)
- time step (dt)
- previous CV command state (if simulator-side controller is used)

4. Required outputs
- applied CV-phase pack current command for this step
- state label = CV
- telemetry: voltage error, current command, adjusted current
- termination candidate flags:
  - cv_taper_current_candidate
  - safety_candidate

5. Ownership (Simulator vs PyBaMM)
- Simulator:
  - CV phase latch and termination arbitration
  - pack-level current sharing application
  - safety checks at pack/cell level
- PyBaMM:
  - cell dynamics that produce natural taper under voltage-hold semantics
  - measured current/voltage trajectories used for termination checks

---

### 3) Normal Termination (Taper-Current Success)

1. Entry condition
- In CV state.
- Voltage at/above target and current tapered to threshold:
  - v_avg >= CHARGE_VOLTAGE_TARGET
  - i_avg_abs <= I_taper

2. Exit condition
- End current charge cycle with reason = cv_taper_current.

3. Required inputs
- v_a, v_b, v_avg
- i_a, i_b, i_pack, i_avg_abs
- CHARGE_VOLTAGE_TARGET
- I_taper

4. Required outputs
- cycle termination reason = cv_taper_current
- termination timestamp
- termination current and voltage snapshot
- completed cycle bookkeeping update

5. Ownership (Simulator vs PyBaMM)
- Simulator:
  - evaluates and records cycle termination reason
  - finalizes cycle metadata
- PyBaMM:
  - provides physically consistent states at termination instant

---

### 4) Safety Termination (Protective Abort)

1. Entry condition
- Any charge state (CC or CV) when safety bound is violated:
  - v_max >= SAFETY_MAX_CELL_V
- Optional additional safety events may be included later but are out of this minimal contract.

2. Exit condition
- Immediate cycle stop with reason = charge_safety_max_cell_v.

3. Required inputs
- v_a, v_b, v_max
- SAFETY_MAX_CELL_V
- current snapshot (i_a, i_b, i_pack) for diagnostics

4. Required outputs
- cycle termination reason = charge_safety_max_cell_v
- termination timestamp
- safety event snapshot (v_max, current values)
- fault/abort bookkeeping signal

5. Ownership (Simulator vs PyBaMM)
- Simulator:
  - authoritative safety arbiter at pack workflow level
  - cycle abort and safety reporting
- PyBaMM:
  - underlying state trajectory source; does not replace pack-level safety governance

## Invariants (Minimal Contract Rules)

- Safety termination is never treated as normal charge completion.
- Normal charge completion is taper-current based, not duration-based.
- CC->CV transition is target-voltage based.
- State labels and termination reasons are explicit and mutually exclusive for a cycle end event.
- Chen2020 chemistry/parameters are unchanged by this contract.

## Acceptance Criteria for Future Implementation (Reference)

- CV keeps v_avg near CHARGE_VOLTAGE_TARGET in nominal case.
- i_avg_abs decreases through CV and reaches I_taper.
- Nominal termination reason is cv_taper_current.
- Safety termination remains active but does not trigger in nominal CCCV scenario.
