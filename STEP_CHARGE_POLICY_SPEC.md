# Step Charge Policy Design Spec (Design-Only)

- Date: 2026-06-30
- Branch Scope: feature/battery-aging-research
- EDR Alignment: EDR-0001 baseline charger fidelity preserved
- Status: Design approved candidate (no controller implementation in this document)

## Purpose
Prepare Stage 3 policy registry and contracts so a future `step_charge` policy can be added without charger architecture redesign.

This spec does not change Stage 2/4/5/6 ownership or behavior.

## 1) Step Charge Policy Specification

### 1.1 Policy Intent
`step_charge` defines a time/condition-sequenced charge profile for battery-aging experiments.

- Stage 3 responsibility: select target current command from a predefined step schedule.
- Stage 4/5/6 responsibility: termination candidate evaluation, arbitration, and execution remain unchanged.

### 1.2 Step Sequence Definition
A step plan is an ordered list of charge segments:

- `step_id`: unique integer index
- `mode`: `cc_hold` (baseline mode for this branch)
- `target_current_a`: commanded current magnitude for the segment
- `duration_s`: nominal segment duration
- `transition_condition`: condition set that allows advancing to next step
- `notes`: optional experiment annotation

Example design payload (for documentation only):

```json
{
  "policy_id": "step_charge",
  "policy_params": {
    "steps": [
      {"step_id": 1, "mode": "cc_hold", "target_current_a": 8.0, "duration_s": 600, "transition_condition": "time_elapsed"},
      {"step_id": 2, "mode": "cc_hold", "target_current_a": 6.0, "duration_s": 900, "transition_condition": "time_elapsed"},
      {"step_id": 3, "mode": "cc_hold", "target_current_a": 4.0, "duration_s": 1200, "transition_condition": "time_elapsed"}
    ],
    "fallback_mode": "last_valid_step"
  }
}
```

### 1.3 Step Transition Rules
Transition precedence within Stage 3 policy logic (design contract):

1. Validate active step exists and is well-formed.
2. Check transition condition(s) for current step:
   - `time_elapsed`: advance when step elapsed time >= `duration_s`
   - `voltage_threshold` (optional future): advance when `v_max` or `v_avg` reaches configured threshold
   - `current_threshold` (optional future): advance when `i_pack` below configured threshold
3. If condition met, advance to next step and reset step-local elapsed timer.
4. If no next step, hold last valid step target and expose telemetry flag `schedule_complete=true`.
5. If step is invalid, use fallback behavior and set telemetry fault flag.

### 1.4 Telemetry Requirements
Required per-step telemetry for research traceability:

- `policy_id`
- `policy_mode` (`step_charge`)
- `active_step_id`
- `active_step_mode`
- `step_elapsed_s`
- `step_target_current_a`
- `transition_reason` (`none`, `time_elapsed`, `voltage_threshold`, `current_threshold`, `invalid_step_fallback`)
- `schedule_complete` (bool)
- `policy_fault` (bool)
- `policy_fault_reason` (nullable string)

Recommended additional telemetry:

- `step_count_total`
- `step_remaining_s`
- `fallback_used` (bool)

## 2) Required Policy State Definition

`step_charge` requires the following Stage 3 policy state keys:

- `active_step_index` (int)
- `step_start_time_s` (float)
- `step_elapsed_s` (float)
- `schedule_complete` (bool)
- `fallback_used` (bool)
- `last_valid_target_current_a` (float)
- `last_transition_reason` (string)
- `policy_fault` (bool)
- `policy_fault_reason` (string or null)

State initialization contract:

- On cycle start or policy reset:
  - `active_step_index = 0`
  - `step_start_time_s = current_time_s`
  - `step_elapsed_s = 0.0`
  - `schedule_complete = false`
  - `policy_fault = false`

State safety contract:

- Missing or malformed step definition must not break simulation flow.
- Policy must return a bounded fallback target and set `policy_fault=true`.

## 3) Registration Metadata (Stage 3 Registry Prep)

Proposed metadata entry (design-only; not code change):

```python
"step_charge": {
    "policy_id": "step_charge",
    "policy_version": "0.1.0-design",
    "policy_capabilities": {
        "supports_cc": True,
        "supports_cv": False,
        "supports_step_charge": True,
        "supports_discharge": False,
    },
    "required_signals": [
        "time_s", "dt_s", "va", "vb", "v_avg", "v_max", "i_pack"
    ],
    "optional_signals": [
        "temperature_c", "plating_risk_score", "diffusion_estimator", "anode_potential_v",
        "ia", "ib", "cycle_index", "capacity_ah"
    ],
    "evaluator": "_evaluate_step_charge_policy"
}
```

Notes:

- Required signals are aligned with existing Stage 3 registry baseline.
- Optional signals include aging-study relevant context without forcing architecture changes.
- `supports_cv=False` is intentional for initial step-charge research baseline; future revisions may expand.

## 4) Compatibility with Existing Stage 2/4/5/6

### 4.1 Stage 2 (CC->CV transition/latch)
- No ownership change.
- `step_charge` runs inside Stage 3 target generation only.
- If Stage 2 enters CV logic, existing system behavior remains authoritative.

### 4.2 Stage 4 (termination candidate evaluation)
- No rule changes.
- Stage 4 continues using existing measured signals and thresholds.
- `step_charge` telemetry may be logged but does not alter termination criteria.

### 4.3 Stage 5 (termination arbitration)
- No change to arbitration precedence.
- `schedule_complete` is informational in this design and does not override safety/termination logic.

### 4.4 Stage 6 (apply continue/break)
- No behavioral change.
- Existing break/continue mechanism remains the only execution authority.

## Non-Goals (Explicit)
- No PI-style CV policy work
- No charger controller redesign
- No Stage ownership change
- No modification to current baseline charger fidelity from EDR-0001

## Acceptance Checklist (Design Readiness)
- Step schedule schema is documented and unambiguous.
- Transition precedence and fallback behavior are documented.
- Required policy state keys are defined.
- Registry metadata draft is aligned with existing Stage 3 schema.
- Stage 2/4/5/6 compatibility constraints are explicitly preserved.
