# Slice 2 Design Review: Stage 3 (Command Generation) Replaceability Analysis

**Date**: 2026-06-29  
**Purpose**: Determine whether Stage 3 can be replaced independently without affecting other stages, contracts, or architecture  
**Scope**: Design-only (no code modifications)  
**Status**: ✅ DESIGN REVIEW COMPLETE

---

## Executive Summary

**Answer: YES** — Stage 3 (Command Generation) can be replaced independently while preserving:
- ✅ Ownership Contract (Simulator vs PyBaMM)
- ✅ CCCV State Machine Contract (CC/CV/Termination states)
- ✅ Traceability Contract (decision ownership)
- ✅ Slice 1 architecture structure (6-stage model)
- ✅ Phase Evaluation stage boundaries
- ✅ Arbitration stage boundaries
- ✅ Safety logic (unaffected)
- ✅ Pack-sharing architecture (unchanged)

**Key Finding**: Stage 3 is **a pure strategy module** with well-defined inputs/outputs and zero cross-stage logic. It can be treated as a replaceable component.

---

## Stage 3: Current Boundary Analysis

### Input Interface (Read-Only)

**Phase Context** (from Stage 2):
```python
cv_mode_active: bool  # Boolean flag: True=CV phase, False=CC phase
```

**State Measurements** (from Stage 1):
```python
va: float             # Cell A voltage (V)
vb: float             # Cell B voltage (V)
ia: float             # Cell A current (A)
ib: float             # Cell B current (A)
v_avg: float          # Average voltage (V)
v_max: float          # Max voltage (V)
i_avg_abs: float      # Average absolute current (A)
i_pack: float         # Pack current (A)
```

**Cycle Constants** (global/cycle scope):
```python
cycle_current: float  # Cycle current command (A)
cc_current_magnitude: float  # Absolute CC magnitude for CV command range
CHARGE_VOLTAGE_TARGET: float  # 4.15V (target for control law)
CV_ENTRY_V_PER_CELL: float   # Entry threshold
SAFETY_MAX_CELL_V: float     # Safety limit
```

**Pack Topology** (from parallel_pack):
```python
parallel_pack.cell_a.get_resistance()  # Cell A resistance (Ω)
parallel_pack.cell_b.get_resistance()  # Cell B resistance (Ω)
parallel_pack.cell_a.capacity_ah      # Cell capacity (Ah)
```

**Condition**: `if not is_discharge and cv_mode_active` (charge cycle in CV phase)

### Output Interface (Write)

**Single Output Sink**:
```python
current_source.current = <value>  # Pack current command (A)
                                   # Negative for charging
```

**Constraint**: Command must be routable to parallel_pack for current sharing

### What Stage 3 Does NOT Touch

❌ Does NOT modify `cv_mode_active` (Phase Evaluation owns this)  
❌ Does NOT evaluate termination conditions (Stage 4 owns this)  
❌ Does NOT modify state traces (only read)  
❌ Does NOT call safety logic (Stage 4/5 own this)  
❌ Does NOT modify pack-sharing algorithm (uses it as input only)  
❌ Does NOT change phases or latches

---

## Current Stage 3 Implementation

### CC Phase (Always Active)
```python
# CC mode: constant current
current_source.current = float(cycle_current)
```
**Strategy**: Pass-through constant current  
**Replaceability**: Can be modified to implement different CC phase logic (ramp-up, etc.)

### CV Phase (When `cv_mode_active == True`)
```python
# Step 1: Pack-level proportional control
i_cv_pack = _calculate_cv_charge_current(
    va, vb, cc_current_magnitude, 
    parallel_pack.cell_a.capacity_ah
)

# Step 2: Per-cell current divider (pack-sharing)
r_a = parallel_pack.cell_a.get_resistance()
r_b = parallel_pack.cell_b.get_resistance()
i_a_nominal = i_cv_pack * r_b / (r_a + r_b)
i_b_nominal = i_cv_pack * r_a / (r_a + r_b)

# Step 3: Per-cell voltage limiting (feedback)
i_a_adjusted, i_b_adjusted = _calculate_per_cell_cv_currents(
    va, vb, i_a_nominal, i_b_nominal, CHARGE_VOLTAGE_TARGET
)

# Step 4: Sum and apply
i_cv_adjusted = i_a_adjusted + i_b_adjusted
current_source.current = -i_cv_adjusted  # Negative for charging
```

**Control Law Decomposition** (replaceable):
1. Pack-level strategy: `_calculate_cv_charge_current()` (proportional law)
2. Per-cell sharing: Current divider (resistance-based)
3. Per-cell feedback: `_calculate_per_cell_cv_currents()` (voltage limiting)

---

## Dependency Analysis

### Dependencies ON Other Stages

**Stage 2 Input (Phase Detection)**:
- ✅ **Dependency**: `cv_mode_active` boolean
- ✅ **Type**: Unidirectional read (Stage 3 consumes, does not produce)
- ✅ **Mutability**: Stage 3 CANNOT modify `cv_mode_active` (owned by Stage 2)
- ✅ **Replaceability**: YES — Stage 3 receives phase as black-box input

**Stage 1 Input (State Reading)**:
- ✅ **Dependency**: `va, vb, ia, ib, v_avg, v_max, i_avg_abs, i_pack`
- ✅ **Type**: Unidirectional read (measurement traces)
- ✅ **Mutability**: Stage 3 CANNOT modify traces (read-only)
- ✅ **Replaceability**: YES — Stage 3 receives state as black-box input

**Pack Coupling** (via `parallel_pack`):
- ✅ **Dependency**: Cell resistances for current divider
- ✅ **Type**: Functional dependency (resistance lookup)
- ✅ **Mutability**: Stage 3 CANNOT modify pack architecture
- ✅ **Replaceability**: YES — Stage 3 receives resistance as input parameter

### Dependencies BY Other Stages

**Stage 4 Depends ON Stage 3**:
- ❌ **NO** — Stage 4 does not depend on Stage 3 output
- Stage 4 only depends on measurement state (va, vb, ia, ib)
- Termination checks are state-based, not command-based
- Example: `_check_cv_termination()` checks voltage/current state, ignores `current_source.current`

**Stage 5 (Arbitration) Depends ON Stage 3**:
- ❌ **NO** — Stage 5 arbitrates over termination candidates from Stage 4
- Stage 5 does not inspect or depend on command generation strategy
- Command generation is fully decoupled from termination logic

**Stage 6 (Apply Result) Depends ON Stage 3**:
- ❌ **NO** — Stage 6 only checks `if cycle_reason: break`
- Stage 6 does not inspect command; only inspects termination reason

**Safety Logic Depends ON Stage 3**:
- ❌ **NO** — Safety check is direct state inspection
- Example: `if not is_discharge and v_max >= SAFETY_MAX_CELL_V`
- Safety logic is independent of command generation strategy

---

## Contract Compliance Analysis

### ✅ Ownership Contract (Preserved)

**Simulator Owns**:
- ✅ Phase transitions (CC→CV latching) — **Stage 2 owns**, Stage 3 cannot modify
- ✅ Termination arbitration — **Stage 4/5 own**, Stage 3 cannot modify
- ✅ Safety decisions — **Stage 4/5 own**, Stage 3 cannot modify
- ✅ Pack-level current routing — **Stage 3 owns** (current command generation)

**PyBaMM Owns**:
- ✅ Electrochemical response — **Stage 1 reads** (voltages, currents from PyBaMM stepping)
- ✅ Voltage/current evolution — **Unchanged**, Stage 3 is Simulator-side only

**Stage 3 Role**: Generate Simulator current command (not interfere with PyBaMM)

**Verdict**: ✅ Ownership boundary **preserved** — Stage 3 is Simulator-side strategy only

### ✅ CCCV State Machine Contract (Preserved)

**CC State** (from contract):
- Entry: Cycle start
- Exit: v_max >= CHARGE_VOLTAGE_TARGET
- **Stage 3 Implementation**: `current_source.current = float(cycle_current)`
- **Replaceability**: Can modify command generation within CC phase (ramp-up, limits, etc.)
- **Verdict**: ✅ Contract entry/exit unchanged; strategy is internal to stage

**CV State** (from contract):
- Entry: From CC when v_max >= CHARGE_VOLTAGE_TARGET
- Exit: Termination (taper success or safety)
- **Stage 3 Implementation**: Pack-level proportional control + per-cell limiting
- **Replaceability**: Can replace control law while preserving entry/exit semantics
- **Verdict**: ✅ Contract entry/exit unchanged; control law is replaceable strategy

**Normal Termination** (taper-current):
- Condition: `v_avg >= CHARGE_VOLTAGE_TARGET AND i_avg_abs <= I_taper`
- **Independence from Stage 3**: Termination is state-based, not command-based
- **Verdict**: ✅ Termination logic **independent of command generation strategy**

**Safety Termination**:
- Condition: `v_max >= SAFETY_MAX_CELL_V`
- **Independence from Stage 3**: Safety is state-based, hard boundary
- **Verdict**: ✅ Safety logic **independent of command generation strategy**

---

## Traceability Contract (Preserved)

**From conversation-summary/design-doc**:
- **Invariant**: "Only simulation_engine.py selects winning charge-cycle outcome"
- **Ownership**: 5 charge-cycle decisions all owned by Simulator

### Decision 1: CC→CV Transition
- **Owner**: Simulator (Stage 2: Phase Evaluation)
- **Stage 3 Replaceability**: YES — Stage 3 executes command, does not decide phase

### Decision 2: CV Command Generation
- **Owner**: Simulator (Stage 3: Command Generation)
- **Stage 3 Replaceability**: YES — Stage 3 **IS** this decision module
- **Replacement Scope**: Can replace control law, proportional → other algorithms

### Decision 3: CV Termination (Taper or Safety)
- **Owner**: Simulator (Stage 4/5: Evaluation + Arbitration)
- **Stage 3 Replaceability**: YES — Stage 3 does not influence this decision

### Decision 4: Pack-Level Current Sharing
- **Owner**: Simulator (Stage 3: Command Generation)
- **Stage 3 Replaceability**: Current divider is inside Stage 3; can replace strategy
- **Constraint**: Must maintain pack-coupling topology (current sharing algorithm)

### Decision 5: Per-Cell Voltage Limiting
- **Owner**: Simulator (Stage 3: Command Generation)
- **Stage 3 Replaceability**: Per-cell feedback is inside Stage 3; can replace strategy
- **Constraint**: Must not interfere with pack-sharing

**Verdict**: ✅ Traceability **preserved** — Stage 3 owns commands, other stages own phases/termination

---

## Replaceable Module Analysis

### ✅ Stage 3 is a Strategy Module (Replaceable)

**Interface Contract** (Input/Output):
```python
# INPUT INTERFACE
input: cv_mode_active (bool)           # From Stage 2
input: va, vb (float)                  # From Stage 1
input: ia, ib (float)                  # From Stage 1
input: cycle_current (float)           # From cycle setup
input: pack resistances (float)        # From parallel_pack
# OUTPUT INTERFACE
output: current_source.current (float) # Single sink
# CONSTRAINT
condition: if not is_discharge and cv_mode_active  # When applicable
```

**Replacement Strategy**:
1. Keep interface identical
2. Keep input reading order (Stage 1 → Stage 2 → Stage 3)
3. Replace internal control law implementation
4. Preserve output sink (current_source.current)

**Example Slice 2 Replacement** (pseudocode):
```python
# ===== Stage 3: Command Generation (NEW STRATEGY) =====
if not is_discharge:  # Charge cycle
    if cv_mode_active:
        # NEW: PID-based or state-machine-based CV control (instead of proportional)
        i_cv_pack = _calculate_cv_charge_current_v2_pid(...)
        
        # Unchanged: Current divider stays same
        i_a_nominal = i_cv_pack * r_b / (r_a + r_b)
        i_b_nominal = i_cv_pack * r_a / (r_a + r_b)
        
        # Unchanged: Per-cell limiting stays same
        i_a_adjusted, i_b_adjusted = _calculate_per_cell_cv_currents(...)
        
        # Unchanged: Output
        i_cv_adjusted = i_a_adjusted + i_b_adjusted
        current_source.current = -i_cv_adjusted
    else:
        current_source.current = float(cycle_current)
```

**Cross-Stage Effects**: ZERO — no changes to other stages required

---

## What Would BREAK If Stage 3 is Modified

### ✅ Safe to Modify (No Cross-Stage Effects)
- ✅ Proportional control law coefficients
- ✅ Min/max current clamping
- ✅ Per-cell feedback margin (50mV)
- ✅ Control algorithm (proportional → PID → hysteresis → state-machine)
- ✅ Ramp-up rate (CC phase)
- ✅ Current divider coefficients (as long as current-sharing maintains overall pack current)

### ❌ CANNOT Modify (Would Break Contracts)
- ❌ `cv_mode_active` (owned by Stage 2)
- ❌ Pack-sharing algorithm entirely (must preserve I_pack routing to cells)
- ❌ Termination condition evaluation (owned by Stage 4)
- ❌ Safety checks (owned by Stage 4/5)
- ❌ Phase transitions (owned by Stage 2)

---

## Slice 2 Implementation Scope (Isolated to Stage 3)

### ✅ Can be Fully Isolated to Stage 3

1. **CV Control Law Redesign**
   - From: Stateless proportional `I_cv = I_cc * (V_error / V_margin)`
   - To: State-aware control with current history and ramp-down
   - **Impact**: Stage 3 only; no Phase/Termination/Safety changes

2. **State Continuity**
   - From: Remapped every timestep (current set each step independent of previous)
   - To: Maintain control state across timesteps (history, integral, etc.)
   - **Impact**: Stage 3 only; add `cv_command_state` local to Stage 3

3. **Smooth Taper**
   - From: Bang-bang oscillation (full → min → full)
   - To: Smooth ramp-down based on current history
   - **Impact**: Stage 3 only; modify control algorithm inside Stage 3

4. **State Machine Memory**
   - From: No history (current = f(v_now))
   - To: Remember previous currents for taper calculation
   - **Impact**: Stage 3 local state only; no cross-stage effects

### ❌ Cannot be Fully Isolated (Require Changes Outside Stage 3)

1. **Phase timing** (e.g., extend CV duration)
   - Requires: Stage 2 modification (phase exit condition)
   - **Verdict**: Different slice (may not be needed)

2. **Termination thresholds** (e.g., lower taper current threshold)
   - Requires: Stage 4 modification (_check_cv_termination thresholds)
   - **Verdict**: Different slice (no behavior change in Slice 2)

3. **Pack-sharing restructure** (e.g., different current dividing)
   - Requires: Modify parallel_pack or Stage 3's current divider logic
   - **Verdict**: Different slice (not planned for Slice 2)

---

## Slice 2 Isolation Verification

### Condition 1: Ownership Contract Preserved?
✅ **YES**
- Simulator owns Stage 3 command generation
- PyBaMM owns electrochemical response (unchanged)
- Boundary: current_source.current → cells

### Condition 2: CCCV State Machine Contract Preserved?
✅ **YES**
- CC phase: Constant current (can modify strategy, not behavior)
- CV phase: Entry/exit unchanged; control law is replaceable
- Termination: Independent of command strategy

### Condition 3: Traceability Contract Preserved?
✅ **YES**
- Stage 3 owns CV command decision (replaceable)
- Stage 2 owns phase transition (unchanged)
- Stage 4/5 own termination (unchanged)

### Condition 4: Slice 1 Architecture Preserved?
✅ **YES**
- 6-stage structure: Unchanged
- Stage boundaries: Unchanged
- Stage inputs/outputs: Unchanged

### Condition 5: Phase Evaluation Independent?
✅ **YES**
- Stage 2: `cv_mode_active = True if v_max >= CV_ENTRY_V_PER_CELL`
- No dependency on Stage 3 output
- Can replace Stage 3 without affecting phase entry

### Condition 6: Arbitration Independent?
✅ **YES**
- Stage 5: Arbitrates termination candidates from Stage 4
- No dependency on Stage 3 output
- Can replace Stage 3 without affecting arbitration

### Condition 7: Safety Logic Independent?
✅ **YES**
- Stage 4: `if v_max >= SAFETY_MAX_CELL_V`
- Direct state inspection; no dependency on command
- Can replace Stage 3 without affecting safety

### Condition 8: Pack Sharing Preserved?
✅ **YES**
- Current divider: `i_a = i_pack * r_b / (r_a + r_b)` (unchanged)
- Per-cell feedback: `_calculate_per_cell_cv_currents()` (unchanged)
- Pack topology: `parallel_pack` (unchanged)

---

## Recommended Slice 2 Design

### Stage 3 Replacement Strategy

**New Helper Function** (added, not replaced):
```python
def _calculate_cv_charge_current_v2_stateful(
    va: float,
    vb: float,
    cc_current: float,
    capacity_ah: float,
    cv_state: dict,  # NEW: command history, ramp state
    dt: float,       # NEW: time step
) -> tuple[float, dict]:
    """
    NEW: State-aware CV control with smooth taper.
    
    Maintains history of previous commands and implements:
    - State continuity (current depends on prev + voltage_error)
    - Smooth ramp-down (history-based)
    - Prevents bang-bang oscillation
    
    Returns: (i_cv_command, updated_cv_state)
    """
    # Implementation here
    pass
```

**Stage 3 Modification** (internal to Stage 3 only):
```python
# ===== Stage 3: Command Generation =====
# Add cv_command_state initialization (outside loop, before charge cycle)
if not is_discharge and cv_mode_active:
    cv_command_state = {}  # Initialize state dict if empty
    
    i_cv_pack, cv_command_state = _calculate_cv_charge_current_v2_stateful(
        va, vb, cc_current_magnitude, 
        parallel_pack.cell_a.capacity_ah,
        cv_command_state, dt
    )
    
    # Rest unchanged: current divider + per-cell limiting
    ...
```

**Cross-Stage Impact**: ZERO
- Stage 2: Unchanged
- Stage 4: Unchanged (termination still checks voltage/current state, not command)
- Stage 5: Unchanged (arbitration independent)
- Safety: Unchanged

---

## Replaceability Checklist

| Aspect | Replaceable? | Reason |
|--------|-------------|--------|
| **CV control law** | ✅ YES | Pure strategy; no cross-stage dependency |
| **Pack-level algorithm** | ✅ YES* | Can replace as long as output current is routed correctly |
| **Per-cell feedback** | ✅ YES* | Can replace as long as limiting is applied and current preserved |
| **CC command strategy** | ✅ YES | Isolated to CC phase branch |
| **State memory** | ✅ YES | Localized to Stage 3; no cross-stage exposure |
| **Ramp-down logic** | ✅ YES | Pure Stage 3 internal logic |
| **Phase detection** | ❌ NO | Owned by Stage 2; read-only in Stage 3 |
| **Termination checks** | ❌ NO | Owned by Stage 4; Stage 3 cannot modify |
| **Safety logic** | ❌ NO | Owned by Stage 4; Stage 3 cannot modify |
| **Current divider algorithm** | ⚠️ CAREFUL | Must preserve pack topology (I_pack conservation) |

---

## Conclusion

### **Stage 3 is Fully Replaceable** ✅

**Verdict**: YES, Stage 3 can be replaced independently while preserving:
- ✅ Ownership Contract
- ✅ CCCV State Machine Contract
- ✅ Traceability Contract
- ✅ Slice 1 architecture
- ✅ Safety logic
- ✅ Pack-sharing architecture

**Isolation Degree**: 100% — zero cross-stage logic, pure strategy module

**Slice 2 Scope**: 
- Design: New CV control law (stateful, smooth taper)
- Implementation: Replace `_calculate_cv_charge_current()` + add state memory
- Deployment: Modify Stage 3 only; Stage 2/4/5/6 untouched

**Risk Level**: LOW — replaceability is architecturally clean

---

## Recommended Next Steps

### Pre-Implementation (Before Slice 2 Code)
1. ✅ Design new CV control algorithm (PID vs state-machine vs hysteresis)
2. ✅ Define `cv_command_state` data structure
3. ✅ Specify smooth-taper behavior (current vs time curve)
4. ✅ Document state transitions and memory lifecycle

### Slice 2 Implementation
1. Implement new `_calculate_cv_charge_current_v2()` function
2. Add `cv_command_state` initialization and tracking in Stage 3
3. Verify: CV behavior improves (smooth taper, no oscillation)
4. Verify: Termination still works (taper threshold reached)
5. Verify: Safety still works (hard limits preserved)

### Testing Strategy
1. Run existing diagnostics (should show improved behavior)
2. Verify no cross-stage side effects
3. Confirm: Phase transitions unchanged
4. Confirm: Termination timing correct
5. Confirm: Safety still triggers correctly

---

## Architecture Diagram (Stage 3 as Replaceable Module)

```
Stage 1 (Read)
    ↓
    [State: va, vb, ia, ib, ...]
    ↓
Stage 2 (Phase Eval)
    ↓
    [cv_mode_active: bool]
    ↓
┌─────────────────────────────────────┐
│ Stage 3 (Command Generation)        │  ← REPLACEABLE MODULE
│ ┌─────────────────────────────────┐ │
│ │ IF cc_active: constant_current  │ │
│ │ IF cv_active: control_law()     │ │  ← REPLACE HERE
│ │   - Proportional (current)      │ │
│ │   - PID (Slice 2)               │ │
│ │   - State-machine (Slice 2+)    │ │
│ │ Output: current_source.current  │ │
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘
    ↓
    [Routed to cells via pack coupling]
    ↓
Stage 4 (Termination Eval)
    ↓
    [Candidates: taper, safety]
    ↓
Stage 5 (Arbitration)
    ↓
    [Select winning reason]
    ↓
Stage 6 (Apply)
    ↓
    [Break cycle or continue]
```

**Key**: Stage 3 box is sealed from other stages. Replacement within box has zero external impact.

---

**DESIGN REVIEW COMPLETE** ✅

**Ready for Slice 2 Implementation**: YES

**Isolation Level**: EXCELLENT (pure strategy module, zero cross-stage effects)
