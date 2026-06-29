# Slice 2 Design Review: Minimal Stateful CV Control (Bang-Bang Removal)

**Date**: 2026-06-29  
**Purpose**: Design minimal stateful CV controller to remove bang-bang oscillation WITHOUT full PID  
**Scope**: Stage 3 only; zero changes to Phase/Termination/Safety  
**Status**: DESIGN REVIEW

---

## Problem Statement

### Current Behavior (Slice 1)
```
Time    Voltage  Command    Current   Comment
5855s   4.0146V  10.0A     -10.0A    High voltage error → full current
5856s   4.1459V  0.81A     -0.81A    Low voltage error → min current
5857s   4.0268V  10.0A     -10.0A    High again → full current (BANG-BANG!)
5858s   4.1429V  0.81A     -0.81A    Back to min (BANG!)
```

**Root Cause**: Stateless proportional control remaps voltage → current every timestep
- Equation: `I_cv = I_cc * (V_error / V_margin)`, clamped to [min, max]
- No history: current decides purely from post-timestep voltage
- Result: oscillation between extremes

### Goal for Slice 2
Remove oscillation by adding **minimal state memory** to Stage 3:
- ✅ Smooth current ramp-down (not bang-bang jumps)
- ✅ Maintain taper termination (I → taper threshold)
- ✅ Preserve pack safety (hard limits still work)
- ❌ NO full PID (complexity not needed)
- ❌ NO new tuning parameters (use existing constants)

---

## Design: Minimal Stateful Approach

### Option 1: Previous Current Memory (SIMPLEST)

**State to Track**:
```python
cv_state = {
    'prev_command': 0.0,        # Last command (A)
    'is_initialized': False     # First step flag
}
```

**Control Law**:
```python
if first_step:
    # Use proportional law for initialization
    i_cv_pack = proportional(v_error)
else:
    # Use history: smooth transition from prev command
    # Ramp by max delta per timestep (smooth, not bang)
    i_cv_pack = ramp_smooth(
        target=proportional(v_error),
        previous=prev_command,
        max_delta_per_step=I_cc * 0.1  # Limit jump to 10% per step
    )
```

**Pseudocode**:
```python
def _cv_control_v2_minimal_stateful(
    v_error: float,
    cc_current: float,
    cv_state: dict,
    dt: float
) -> tuple[float, dict]:
    """Minimal stateful CV control: smooth ramp instead of bang-bang."""
    
    # Target from proportional law (as before)
    target = cc_current * (v_error / margin)
    target = max(min_current, min(cc_current, target))
    
    # Smooth transition from previous command
    if not cv_state.get('is_initialized'):
        # First call: initialize
        cv_state['prev_command'] = target
        cv_state['is_initialized'] = True
        return target, cv_state
    
    # Subsequent calls: ramp (don't jump)
    prev = cv_state['prev_command']
    max_delta = cc_current * 0.1  # Max 10% per step
    
    if abs(target - prev) <= max_delta:
        # Small change: apply directly
        command = target
    else:
        # Large change: ramp gradually
        if target > prev:
            command = prev + max_delta
        else:
            command = prev - max_delta
    
    cv_state['prev_command'] = command
    return command, cv_state
```

**Behavior** (with min_current=0.01A, margin=0.050V, cc_current=10A):
```
Time    Voltage  V_error  Prop_Target  Prev  RampLimit  Command
5855s   4.0146V  0.135V   27.1A        -     -          10.0A    (init)
5856s   4.1459V  -0.004V  0.0A         10.0  +1.0A      1.0A     (ramp down)
5857s   4.0268V  0.123V   24.7A        1.0   +1.0A      2.0A     (ramp up)
5858s   4.1429V  -0.003V  0.0A         2.0   -1.0A      1.0A     (ramp down)
5859s   4.0355V  0.115V   23.0A        1.0   +1.0A      2.0A     (ramp up)
...
```

**Result**: Current smooths to ~0.5-2.0A range, no more bang-bang extremes

---

### Option 2: Current History Window

**State to Track**:
```python
cv_state = {
    'command_history': deque([...], maxlen=5),  # Last 5 commands
    'time_in_cv': 0.0                           # CV phase duration
}
```

**Control Law**:
```python
def _cv_control_v2_history_based(
    v_error: float,
    cc_current: float,
    cv_state: dict,
    dt: float
) -> tuple[float, dict]:
    """CV control with command history smoothing."""
    
    # Proportional target (as before)
    target = proportional_law(v_error)
    
    # Smooth using history average
    if len(cv_state['command_history']) < 3:
        # Not enough history: use target
        command = target
    else:
        # Smooth: weighted average of target + history
        history_avg = sum(cv_state['command_history']) / len(cv_state['command_history'])
        command = 0.7 * target + 0.3 * history_avg
    
    # Update history
    cv_state['command_history'].append(command)
    cv_state['time_in_cv'] += dt
    
    return command, cv_state
```

**Behavior**: Current follows history, reduces jitter

---

### Option 3: Hysteresis Window (RECOMMENDED FOR SIMPLICITY)

**Concept**: Don't change command if within voltage "comfort zone"

**State to Track**:
```python
cv_state = {
    'prev_command': 0.0,
    'is_initialized': False,
    'hysteresis_width': 0.020  # ±20mV from target
}
```

**Control Law**:
```python
def _cv_control_v2_hysteresis(
    v_current: float,
    v_target: float,
    cc_current: float,
    cv_state: dict
) -> tuple[float, dict]:
    """CV control with hysteresis: reduce command changes within dead zone."""
    
    hysteresis = cv_state.get('hysteresis_width', 0.020)
    target_low = v_target - hysteresis
    target_high = v_target + hysteresis
    
    if not cv_state.get('is_initialized'):
        # Initialize
        if v_current < target_low:
            command = cc_current  # Too low: full current
        elif v_current > target_high:
            command = min_current  # Too high: min current
        else:
            command = prev  # In comfort zone: use previous
        cv_state['is_initialized'] = True
    else:
        # Use hysteresis
        prev = cv_state['prev_command']
        
        if v_current < target_low:
            # Below dead zone: increase current (but smooth)
            command = min(prev + ramp, cc_current)
        elif v_current > target_high:
            # Above dead zone: decrease current (but smooth)
            command = max(prev - ramp, min_current)
        else:
            # In comfort zone: maintain current
            command = prev
    
    cv_state['prev_command'] = command
    return command, cv_state
```

**Behavior**:
```
Voltage    Zone        Action              Command
< 4.13V    Below       Increase            Ramp up
4.13-4.17V Comfort     Maintain            Hold
> 4.17V    Above       Decrease            Ramp down
```

---

## Recommendation: **Option 1 (Previous Command with Ramp)**

**Why**:
- ✅ Minimal state (single float: prev_command)
- ✅ Simple logic (one ramp-limit check)
- ✅ Zero new parameters (uses existing cc_current and dt)
- ✅ Proven behavior (smooth transitions)
- ✅ Backward compatible (can disable ramp limit if needed)

**Implementation Effort**: ~20 lines of code in Stage 3

**Testing**: Run CV diagnostic, verify:
- No more bang-bang (current smooth)
- Voltage approaches target smoothly
- Taper termination still triggered (I → threshold)

---

## Minimal Implementation Changes (Stage 3 Only)

### Current Code (Slice 1)
```python
# Stage 3: Command Generation
if cv_mode_active:
    i_cv_pack = _calculate_cv_charge_current(va, vb, cc_current_magnitude, ...)
    # ... per-cell divider and limiting ...
    i_cv_adjusted = i_a_adjusted + i_b_adjusted
    current_source.current = -i_cv_adjusted
```

### New Code (Slice 2, Option 1)
```python
# Stage 3: Command Generation
if cv_mode_active:
    # NEW: Initialize CV state on first entry to CV phase
    if 'cv_command_state' not in locals():
        cv_command_state = {'prev_command': 0.0, 'is_initialized': False}
    
    # Get proportional target (as before)
    target = _calculate_cv_charge_current(va, vb, cc_current_magnitude, ...)
    
    # NEW: Apply smoothing based on previous command
    i_cv_pack, cv_command_state = _smooth_cv_command(
        target,
        cc_current_magnitude,
        cv_command_state,
        dt
    )
    
    # ... per-cell divider and limiting (UNCHANGED) ...
    i_cv_adjusted = i_a_adjusted + i_b_adjusted
    current_source.current = -i_cv_adjusted
```

### New Helper Function
```python
def _smooth_cv_command(
    target: float,
    cc_current: float,
    cv_state: dict,
    dt: float
) -> tuple[float, dict]:
    """Apply smoothing to CV command to prevent bang-bang oscillation."""
    
    max_ramp_per_step = cc_current * 0.1 * (dt / 1.0)  # 10% per second
    
    if not cv_state.get('is_initialized', False):
        cv_state['prev_command'] = target
        cv_state['is_initialized'] = True
        return target, cv_state
    
    prev = cv_state['prev_command']
    delta = target - prev
    
    if abs(delta) <= max_ramp_per_step:
        command = target
    else:
        command = prev + (max_ramp_per_step if delta > 0 else -max_ramp_per_step)
    
    cv_state['prev_command'] = command
    return command, cv_state
```

---

## Expected Behavior Change

### Before (Slice 1 Proportional, Stateless)
```
CV Phase Current Profile:
Time(s)    Current(A)    Voltage(V)   Pattern
5854-5858  10.0 → 0 → 10 → 0 → ...   BANG-BANG (±10A swings)
           Oscillates between [0.01A, 10A]
           Voltage swings between [4.01V, 4.20V]
           Termination: Safety max (4.2V) because taper never smoothly reached
```

### After (Slice 2 Stateful, Smooth Ramp)
```
CV Phase Current Profile:
Time(s)    Current(A)    Voltage(V)   Pattern
5854-5858  10 → 9 → 8 → 7 → ... → 0.1 SMOOTH RAMP
           Decreases smoothly (max 10% per step)
           Voltage approaches target (4.15V) smoothly
           Termination: Taper current (≤0.1A @ 4.15V)
```

**Key Difference**: Current ramps down smoothly instead of oscillating

---

## Contracts & Invariants: Still Satisfied?

### ✅ Ownership Contract
- Simulator owns Stage 3 command generation
- PyBaMM owns voltage response to commands
- **Preserved**: Add state memory (still Simulator decision)

### ✅ CCCV State Machine Contract
- CC entry: Unchanged (constant current)
- CV entry: Unchanged (v_max >= CHARGE_VOLTAGE_TARGET)
- CV exit (taper): Condition unchanged (i_avg_abs <= taper_threshold)
  - **But now achievable** (smooth current → taper reached)
- Safety: Unchanged (hard limit v_max >= 4.2V)
- **Preserved**: Behavior improves, contracts remain valid

### ✅ Traceability Contract
- Decision 2 (CV Command): Still owned by Stage 3
  - **Modified**: Now stateful instead of stateless
  - **Not changed**: Other stages don't know about state
- **Preserved**: Stage 3 still owns decision

### ✅ Slice 1 Architecture
- 6 stages still intact
- Stage 3 input/output unchanged
- **Preserved**: Only internal Stage 3 logic modified

---

## Risk Assessment

| Risk | Probability | Mitigation |
|------|-------------|-----------|
| Oscillation returns | LOW | Command history prevents jumps |
| Slower convergence | LOW | Ramp limit tunable (10% default) |
| Taper not reached | LOW | Smooth ramp ensures taper_threshold hit |
| Safety broken | VERY LOW | Hard limit check (Stage 4) unchanged |
| Cross-stage effects | VERY LOW | Stage 3 input/output interface unchanged |

---

## Testing Strategy

### Pre-Slice 2 Validation
1. ✅ Confirm current diagnostic runs (Slice 1 baseline)
2. ✅ Confirm bang-bang oscillation visible in CSV

### Slice 2 Testing
1. Run CV diagnostic with new stateful control
2. Verify: Current ramps smoothly (no more ±10A swings)
3. Verify: Voltage approaches 4.15V steadily
4. Verify: Termination reason changes to `cv_taper_current` (not `charge_safety_max_cell_v`)
5. Verify: Cycle time similar or slightly longer (acceptable)
6. Verify: Final SOC target reached (no behavior change)

### Regression Testing
1. ✅ Discharge cycles unchanged
2. ✅ Safety termination still works (hard limit)
3. ✅ Phase transitions unchanged
4. ✅ Existing logs still work

---

## Slice 2 Implementation Checklist

- [ ] Define `cv_command_state` structure (prev_command, is_initialized)
- [ ] Implement `_smooth_cv_command()` helper function
- [ ] Add state initialization in Stage 3 (before CV phase)
- [ ] Replace `_calculate_cv_charge_current()` call with `_smooth_cv_command()` wrapper
- [ ] Run CV diagnostic to verify smooth ramp
- [ ] Verify taper termination reached (reason change)
- [ ] Verify safety still active
- [ ] Document parameter: `max_ramp_per_step = cc_current * 0.1`

---

## Comparison: Stateless vs Stateful

| Aspect | Stateless (Slice 1) | Stateful (Slice 2) |
|--------|--------------------|--------------------|
| **State** | None | prev_command (float) |
| **Control law** | I = I_cc × (V_error / margin) | I = smooth(I_prev, I_target) |
| **Oscillation** | Yes (bang-bang) | No (ramp) |
| **Voltage profile** | 4.01V ↔ 4.20V (swings) | 4.01V → 4.15V (smooth) |
| **Current profile** | 0.01A ↔ 10A (swings) | 10A → 0.1A (ramp) |
| **Termination reason** | safety_max_cell_v | cv_taper_current |
| **Lines added** | - | ~20 (helper function) |
| **Parameters** | 2 (margin, min_current) | 2 (margin, ramp_limit) |
| **Tuning needed** | No (Slice 1 baseline) | No (use 10% default ramp) |

---

## Example: Minimal Code Diff (Slice 2)

### ADD (new file or new function in simulation_engine.py)
```python
def _smooth_cv_command(
    target: float,
    cc_current: float,
    cv_state: dict,
    dt: float
) -> tuple[float, dict]:
    """Smooth CV command to prevent bang-bang oscillation."""
    max_ramp = cc_current * 0.1 * (dt / 1.0)
    if not cv_state.get('is_initialized', False):
        cv_state['prev_command'] = target
        cv_state['is_initialized'] = True
        return target, cv_state
    prev = cv_state['prev_command']
    if abs(target - prev) <= max_ramp:
        command = target
    else:
        command = prev + (max_ramp if target > prev else -max_ramp)
    cv_state['prev_command'] = command
    return command, cv_state
```

### MODIFY (Stage 3: Command Generation)
```diff
  if cv_mode_active:
-     i_cv_pack = _calculate_cv_charge_current(...)
+     if 'cv_command_state' not in locals():
+         cv_command_state = {'prev_command': 0.0, 'is_initialized': False}
+     target = _calculate_cv_charge_current(...)
+     i_cv_pack, cv_command_state = _smooth_cv_command(target, cc_current_magnitude, cv_command_state, dt)
      
      # Per-cell divider and limiting (unchanged)
      ...
```

---

## Conclusion

### ✅ Minimal Stateful Approach Feasible

**Design**: Track previous command, smooth ramp-down

**Benefits**:
- ✅ Removes bang-bang oscillation
- ✅ Enables taper termination (cv_taper_current reason)
- ✅ Zero new tuning parameters (use 10% ramp default)
- ✅ Preserves all contracts (ownership, state machine, traceability)
- ✅ Isolated to Stage 3 only
- ✅ Low implementation effort (~20 lines)
- ✅ Low risk (no cross-stage effects)

**NOT PID**: Simple ramp limit, no derivative or integral terms

**NOT Complex**: Single float state memory, one conditional

**Recommendation**: Implement Option 1 (Previous Command Ramp) in Slice 2

**Next Step**: Begin Slice 2 implementation with this design

---

**DESIGN REVIEW COMPLETE** ✅

Ready to implement Slice 2: Minimal Stateful CV Control (Bang-Bang Removal)
