# DFN Integration Gap Analysis

## Current State

### 1) Current source of each quantity

| Quantity | Current Source | Where It Is Computed | Notes |
|---|---|---|---|
| SOC | DFN solution state (Discharge capacity [A.h]) mapped to percent | PyBaMMCellModel._extract_soc_from_solution -> get_soc/update | Formula: SOC[%] = initial_SOC[%] - (DischargeCapacity[A.h] / capacity_ah) * 100 |
| Voltage | DFN output variable | PyBaMMCellModel._extract_voltage after Simulation.solve/step | Reads Terminal voltage [V] (fallback Voltage [V]) |
| Resistance | Placeholder equation | PyBaMMCellModel.get_resistance | base_r = 0.03 + 0.01 * ((100 - SOC)/100), then + offset |
| Capacity | User/profile parameter, static scalar | cell profile capacity_ah -> model constructor | Not currently estimated from DFN state; acts as mapping constant |
| Current sharing | Algebraic split using R_A, R_B | ParallelPackBlock.update | IA = Ipack * RB/(RA+RB), IB = Ipack * RA/(RA+RB) |

### 2) Which quantities come from PyBaMM today?

- SOC: Yes, in current code path, derived from DFN Discharge capacity state.
- Voltage: Yes, derived from DFN solution variable.
- Resistance: No.
- Capacity: No (configuration input).
- Current sharing: Indirectly only. Current split logic itself is not DFN physics; it only consumes the resistance values returned by the cell model.

### 3) Which quantities still come from placeholder logic?

- Resistance is fully placeholder.
- Current-sharing law is a simplified resistor-divider equation.
- Effective cell capacity in simulator logic is configuration/profile value, not DFN-estimated usable capacity.
- Fallback voltage path (when PyBaMM step fails) is placeholder linear SOC->V mapping.

## Target State

A DFN-driven battery simulator (not just a DFN voltage visualizer) should have:

- Voltage from DFN.
- SOC from DFN state variable(s).
- Effective resistance used for current split derived from DFN state or DFN-consistent equivalent-circuit linearization.
- Current sharing law driven by DFN-consistent quantities, not static placeholder resistance.

## Required Changes

### 4) Smallest architecture change to make current sharing depend on DFN cell state

Minimum viable change (without touching SimulationEngine):

1. Extend CellModel interface with one new method:
- get_effective_resistance(current, dt) -> float

2. Implement in PyBaMMCellModel using DFN-state-dependent estimate, e.g. finite-difference around current operating point:
- Step or evaluate voltage at I and I + dI over short dt.
- Compute dV/dI as local effective resistance.
- Return positive-clamped value.

3. Keep existing ParallelPackBlock algebraic split, but replace get_resistance() call with get_effective_resistance(...).

Why this is the smallest practical change:
- No SimulationEngine changes.
- No full coupled nonlinear current-balance solver required in Phase 1/2.
- Reuses existing pack block update contract and output ports.

### 5) Smallest architecture change to make SOC come from DFN state instead of coulomb counting

Current code already does this in PyBaMMCellModel:
- SOC is mapped from DFN Discharge capacity state.

Remaining minimal hardening changes:

1. Make SOC source explicit in API/docs:
- Add comment/flag that get_soc() is DFN-derived when _pybamm_enabled is true.

2. Add consistency guard in diagnostics/tests:
- Assert SOC tracks DFN Discharge capacity mapping during runs.

3. Optional robustness:
- Add fallback behavior label when DFN disabled, so downstream code knows SOC source changed.

## Complexity

### Current-sharing DFN dependency upgrade

- Code complexity: Medium
- Algorithmic complexity: Medium to High (depends on resistance extraction method stability)
- Performance cost: Medium to High (extra DFN evaluations per step if finite-difference is used)
- Integration footprint: Small to Medium (CellModel + ParallelPackBlock)

### SOC DFN source

- Code complexity: Low (already integrated)
- Remaining work complexity: Low (tests/docs/diagnostics hardening)
- Performance cost: Low incremental

## Risk

### Technical risk

- Effective resistance from DFN can be numerically noisy and step-size-sensitive.
- Naive dV/dI estimation may destabilize current split in edge cases (near bounds, low dt, stiff states).
- If resistance estimate occasionally goes non-physical (<=0), current sharing can blow up without clamps.

### Product/interpretation risk

- Users may assume full electrochemical coupling once DFN appears in UI; currently pack-level coupling remains simplified.
- Mixed-source state (DFN voltage/SOC + placeholder resistance/current split) can be misread as fully DFN-driven unless explicitly labeled.

### Mitigations

- Keep strict positivity clamps and smoothing on effective resistance.
- Log source-of-truth tags per quantity (DFN vs placeholder) in metadata.
- Add regression tests for monotonicity and boundedness of IA/IB under parameter sweeps.

## Summary Gap

Current implementation is beyond a pure "DFN voltage visualizer" because voltage and SOC are now DFN-state-based. The principal gap to a truly DFN-driven pack simulator is that current sharing is still controlled by placeholder resistance and a simplified algebraic split. The next leverage point is replacing placeholder resistance with DFN-state-derived effective resistance while preserving the existing simulation engine architecture.
