# Slice 1 Architecture Note: Charge-Cycle Logic Refactoring

**Date**: 2026-06-29  
**Purpose**: Document structural refactoring of charge-cycle orchestration logic into explicit state-machine stages while preserving identical runtime behavior.  
**Scope**: `simulation_engine.py` run_simulation() function, lines ~316–421 (charge cycle loop)

---

## Overview

Slice 1 refactoring reorganizes the charge-cycle step loop into **six explicit decision stages**, making the ownership boundary between Simulator (orchestration/arbitration/safety) and PyBaMM (electrochemistry) visually obvious in code.

**Ownership Model (unchanged by refactoring)**:
- **Simulator** owns: phase transitions, termination arbitration, safety decisions
- **PyBaMM** owns: electrochemical evolution, voltage/current response, degradation states
- **Cell models** expose state only; Simulator interprets state and makes decisions

---

## 6-Stage Architecture

### Stage 1: Read State
**Lines**: Gather all current measurements and derived metrics  
**Inputs**: Recent measurement traces (soc_a, soc_b, va, vb, ia, ib)  
**Outputs**: Local state snapshot (v_avg, v_max, i_avg_abs, i_pack)  
**Ownership**: Measurement API (pure data reading)

```python
# Gather all voltages, currents, SOC, and derived values
soc_a = result.soc_a_trace[-1]
soc_b = result.soc_b_trace[-1]
va = result.va_trace[-1]
vb = result.vb_trace[-1]
ia = result.ia_trace[-1]
ib = result.ib_trace[-1]
v_avg = (va + vb) / 2.0
v_max = max(va, vb)
i_avg_abs = abs((ia + ib) / 2.0)
i_pack = ia + ib
```

---

### Stage 2: Phase Evaluation
**Purpose**: Determine CC/CV state and update CV latch state  
**Inputs**: v_max, cv_mode_active (latched state), CV_ENTRY_V_PER_CELL threshold  
**Outputs**: cv_mode_active (updated), cv_mode_duration (incremented or reset)  
**Ownership**: **Simulator** — phase tracking and phase-latch management  
**Invariant**: CV latch is sticky; once true, remains true until cycle end (owned by Simulator)

```python
# Determine CC/CV state and update CV latch
if not is_discharge:  # Charge cycle only
    # CC->CV transition: target-based per-cell entry
    if cv_mode_active or v_max >= CV_ENTRY_V_PER_CELL:
        if not cv_mode_active:
            cv_mode_active = True
            cv_mode_duration = 0.0
            print(f"[Cycle {cycle_idx + 1}] CV entry t={elapsed:.1f}s ...")
        cv_mode_duration += dt
    else:
        cv_mode_duration = 0.0
```

---

### Stage 3: Command Generation
**Purpose**: Generate current command based on phase (CC or CV) and apply control logic  
**Inputs**: 
- Phase (cv_mode_active)
- Cell voltages (va, vb)
- Nominal current command (cc_current_magnitude or CV proportional law)
- Cell resistances (for current divider)

**Outputs**: current_source.current (pack current command)  
**Ownership**: **Simulator** — command generation and current-sharing routing  
**Control Laws**:
- **CC phase**: Pass-through of cycle_current (constant current)
- **CV phase**: 
  1. Pack-level proportional control: `i_cv_pack = _calculate_cv_charge_current(...)`
  2. Per-cell current divider: `i_a_nominal = i_cv_pack * r_b / (r_a + r_b)`
  3. Per-cell voltage limiting: `_calculate_per_cell_cv_currents(...)` (experimental feedback)
  4. Final pack current: `-i_cv_adjusted` (negative for charging)

```python
# Generate current command based on phase
if not is_discharge:  # Charge cycle
    if cv_mode_active:
        # CV mode: pack-level proportional control
        i_cv_pack = _calculate_cv_charge_current(...)
        # Calculate nominal per-cell currents using current divider
        r_a = parallel_pack.cell_a.get_resistance()
        r_b = parallel_pack.cell_b.get_resistance()
        i_a_nominal = i_cv_pack * r_b / (r_a + r_b)
        i_b_nominal = i_cv_pack * r_a / (r_a + r_b)
        # Apply per-cell feedback limiting
        i_a_adjusted, i_b_adjusted = _calculate_per_cell_cv_currents(...)
        # Total pack current
        i_cv_adjusted = i_a_adjusted + i_b_adjusted
        current_source.current = -i_cv_adjusted
    else:
        # CC mode: constant current
        current_source.current = float(cycle_current)
```

---

### Stage 4: Termination Candidate Evaluation
**Purpose**: Check all termination conditions and collect candidates  
**Inputs**:
- All state (soc_a, soc_b, va, vb, ia, ib, etc.)
- All thresholds (SOC bounds, CV_ENTRY_V_PER_CELL, CHARGE_VOLTAGE_TARGET, SAFETY_MAX_CELL_V)
- All stateful context (cv_mode_active, cv_mode_duration)

**Outputs**: cycle_reason (winning candidate), termination_logged flag  
**Ownership**: **Simulator** — condition evaluation (owned by decision logic in Stage 5)

Three candidate evaluations (in order of overwrite precedence):

1. **Candidate 1: Generic Cycle Boundary** (discharge SOC or charge restart logic)
   - Calls: `_cycle_end_reason(is_discharge, soc_a, soc_b, ...)`
   - Applied to: All cycles (discharge and charge)

2. **Candidate 2: CV Taper Termination** (charge, CV phase only)
   - Calls: `_check_cv_termination(va, vb, ia, ib, cv_mode_duration, ...)`
   - Condition: `not is_discharge and cv_mode_active`
   - Overwrites Candidate 1 if true
   - Logs termination reason and measurements

3. **Candidate 3: Safety Termination** (charge, any phase)
   - Condition: `not is_discharge and v_max >= SAFETY_MAX_CELL_V`
   - Overwrites Candidates 1 and 2 if true (highest priority)
   - Logs termination reason and measurements

```python
# Check all termination conditions and build candidates
cycle_reason = ""
termination_logged = False

# Candidate 1: Generic cycle boundary
cycle_reason = _cycle_end_reason(is_discharge, soc_a, soc_b, ...)

# Candidate 2: CV taper termination
if not is_discharge and cv_mode_active:
    cv_termination_reason = _check_cv_termination(...)
    if cv_termination_reason:
        cycle_reason = cv_termination_reason
        print(f"[Cycle {cycle_idx + 1}] Charge termination ... {cv_termination_reason}")
        termination_logged = True

# Candidate 3: Safety termination
if not is_discharge and v_max >= SAFETY_MAX_CELL_V:
    cycle_reason = f"charge_safety_max_cell_v: V_max={v_max:.4f}V >= {SAFETY_MAX_CELL_V:.4f}V"
    print(f"[Cycle {cycle_idx + 1}] Charge termination ... safety")
    termination_logged = True
```

---

### Stage 5: Arbitration
**Purpose**: Select winning termination reason (implicit arbitration via overwrite order)  
**Inputs**: cycle_reason (selected by Stage 4 precedence), termination_logged flag  
**Outputs**: cycle_reason (final), termination context logged  
**Ownership**: **Simulator** — final termination decision

**Precedence (implicit, via overwrite order)**:
1. Generic cycle boundary (Candidate 1) — lowest priority, overwritten by specific checks
2. CV taper termination (Candidate 2) — overrides generic boundary
3. Safety termination (Candidate 3) — highest priority, overrides both taper and generic

**Print fallback** (for generic boundaries not logged by Candidates 2 or 3):
```python
# Apply winning termination reason
if cycle_reason and (not is_discharge) and (not termination_logged):
    print(f"[Cycle {cycle_idx + 1}] Charge termination ... {cycle_reason}")
```

---

### Stage 6: Apply Result
**Purpose**: Execute the winning decision (continue cycle or break)  
**Inputs**: cycle_reason (final winning termination reason)  
**Outputs**: Loop control (break if cycle_reason, else continue)  
**Ownership**: **Simulator** — execution of orchestration decision

```python
# Break cycle if termination reason exists, otherwise continue to next step
if cycle_reason:
    break
```

---

## Refactoring Summary

### Changes Made
1. **Extracted Stage 1 (Read State)**: Moved state reading logic to top of loop, added derived metrics (v_avg, v_max, i_avg_abs, i_pack)
2. **Extracted Stage 2 (Phase Evaluation)**: Isolated CV latch logic into explicit conditional, clarified entry condition
3. **Extracted Stage 3 (Command Generation)**: Separated CC and CV command logic with clear conditional structure
4. **Extracted Stage 4 (Termination Candidate Evaluation)**: Reorganized all three termination candidates with explicit comments identifying each candidate
5. **Extracted Stage 5 (Arbitration)**: Formalized precedence model (implicit via overwrite order, explicit via comments)
6. **Extracted Stage 6 (Apply Result)**: Isolated loop-control decision

### Behavior Preserved
- **CV entry condition**: Identical `v_max >= CV_ENTRY_V_PER_CELL`
- **CV latch**: Identical sticky-true semantics
- **CC command**: Identical pass-through
- **CV command**: Identical proportional law and per-cell limiting
- **Termination evaluation**: Identical order and precedence
- **Logging**: Identical print statements and measurements
- **Cycle control**: Identical break condition

### Variables Extracted to Read State
- `v_avg = (va + vb) / 2.0` — moved to Stage 1 (previously inline)
- `v_max = max(va, vb)` — moved to Stage 1 (previously inline)
- `i_avg_abs = abs((ia + ib) / 2.0)` — moved to Stage 1, reused in all termination logging
- `i_pack = ia + ib` — moved to Stage 1, reused in all logging instead of repeated `ia + ib`

### Removed Variables (optimized)
- `i_pack_entry` — unnecessary; use `i_pack` instead
- `termination_logged` initialization (moved from loop body to Stage 4)

### Comments Enhanced
- Stage headers: Clear visual boundaries between decision stages
- Candidate identifiers: Each termination check labeled "Candidate 1/2/3"
- Precedence notes: Explicit comment on overwrite order and safety priority

---

## Verification Checklist

✓ **Behavior Change**: None — logic identical before/after  
✓ **Logging**: All print statements preserved with identical messages and measurements  
✓ **Diagnostics**: CV phase timeseries diagnostic still runs, produces identical oscillatory CSV output  
✓ **Tests**: Existing test framework still executes  
✓ **Decision Flow**: Now visually obvious in code (6 explicit stages with clear comments)  
✓ **Ownership Model**: Simulator orchestration and PyBaMM electrochemistry boundaries now visually clear

---

## Next Steps (Post-Slice 1)

This refactoring establishes the architectural foundation for future Slice 2+ work:
- **Slice 2**: Redesign CV control law to maintain state continuity and smooth taper (not yet implemented)
- **Slice 2+**: Refactor PyBaMM integration to expose protocol-consistent behavior (not yet implemented)

Current slice (Slice 1) is **architecture cleanup only**. No controller redesign, no physics changes, no new features.

---

## Code Locations

- **Original charge-cycle loop**: [simulation_engine.py](simulation_engine.py#L316-L421)
- **Helper functions (unchanged)**:
  - `_calculate_cv_charge_current()` [line 71]: Stateless proportional CV law
  - `_calculate_per_cell_cv_currents()` [line 103]: Per-cell voltage feedback limiting
  - `_check_cv_termination()` [line 155]: CV taper termination evaluation
  - `_cycle_end_reason()` [line 167]: Generic cycle boundary evaluation
