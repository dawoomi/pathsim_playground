# PyBaMM Phase 1A Validation Report

## Goal
Verify that DFN is actually being solved and that the simulator is consuming DFN outputs in the current architecture.

## Scope Constraints
- No aging/degradation model added.
- No chemistry tuning workflow added.
- No simulation engine architecture overhaul.

## What Was Implemented
1. Voltage trace recording in simulation engine:
- `SimulationResult` now stores `va_trace` and `vb_trace` for every timestep.
- Values are read from `pack_block.cell_a.get_voltage()` and `pack_block.cell_b.get_voltage()`.

2. DFN evidence UI in app:
- `DFN Debug Panel` shows per-cell SOC, terminal voltage, resistance, and current.
- Dedicated voltage plot added (`Cell A Voltage`, `Cell B Voltage` vs time).
- Cycle-state snapshots table for cycle 1/50/100 (if present) with SOC/Voltage start/end.

3. Sensitivity test path:
- Added optional `parameter_overrides` support to `PyBaMMCellModel`.
- App can run a second simulation where only Cell B DFN parameter is changed:
  - Override: `Ambient temperature [K]`.
- Base and modified traces are compared and displayed.

## Direct Answers
### 1) Is DFN actually solving?
Yes.
- `PyBaMMCellModel` builds `pybamm.lithium_ion.DFN()` with `ParameterValues("Chen2020")`.
- It runs `Simulation.solve(...)` at initialization and `Simulation.step(...)` every update.
- Terminal voltage is read from the PyBaMM solution (`Terminal voltage [V]` fallback `Voltage [V]`).

### 2) Is simulator using DFN outputs?
Yes, for voltage.
- The simulation engine records per-step voltage from each cell model via `get_voltage()`.
- The app voltage plot and DFN panel use these recorded traces.

### 3) Which outputs come from DFN?
- Cell terminal voltage (`get_voltage`) from DFN solution variables.
- Voltage traces (`va_trace`, `vb_trace`) shown in UI.

### 4) Which outputs still come from placeholder logic?
- SOC update is currently coulomb counting in `PyBaMMCellModel.update`.
- Internal resistance (`get_resistance`) is still a simple SOC-based placeholder formula + offset.

### 5) What remains lookup-based?
- When backend is `LookupCellModel`, SOC-DCIR table drives resistance.
- In DFN backend mode, profile `soc_dcir_ohm` is ignored (as documented in the app mapping table).

## Sensitivity Evidence (Measured)
Run conditions used for validation script:
- Backend: PyBaMM DFN (Chen2020)
- Pack current: 4.0 A
- Mode: Full Cycle Mode
- Max cycle time: 1200 s
- SOC window: 20% to 80%
- Modified case: Cell B `Ambient temperature [K] = 333.15`

Observed result (base vs modified Cell B parameter):
- Base final Cell B voltage: `3.901364 V`
- Modified final Cell B voltage: `3.931061 V`
- Mean absolute Cell B voltage delta over trace: `0.033435 V`
- Max absolute Cell B voltage delta over trace: `0.038239 V`

Interpretation:
- Changing a DFN parameter in only Cell B produces a measurable voltage trace shift.
- This confirms the DFN solver output is not a dead path and is propagated to app-visible results.

## Current Phase-1A Conclusion
- DFN is integrated and actively solving for voltage.
- Simulation and UI now expose evidence of DFN-driven state evolution.
- SOC and resistance are intentionally still simplified placeholders in this phase.
