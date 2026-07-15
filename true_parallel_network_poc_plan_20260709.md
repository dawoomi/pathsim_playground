# True Parallel Network POC Plan

## A. Problem Statement

The existing `ParallelPackBlock` is a current-splitting approximation, not a true parallel electrical-network model.

- It distributes external pack current between cells.
- It does not solve a shared bus voltage.
- It does not enforce node-voltage constraints.
- It does not allow spontaneous cell-to-cell balancing current during rest.

This distinction matters because a real 2P pack can carry internal circulating current even when external pack current is zero. The present model cannot do that by construction.

## B. Evidence From Current Implementation

### Current split equation

The pack block documents and implements a resistor-divider current split rather than a node solve:

- `parallel_pack_block.py:28` documents `IA = Ipack * (RB / (RA + RB))`
- `parallel_pack_block.py:97` implements `i_a = i_pack * (r_b / r_sum)`
- `parallel_pack_block.py:98` implements `i_b = i_pack * (r_a / r_sum)`

This directly implies that if `i_pack = 0`, then `i_a = 0` and `i_b = 0`.

### Single pack-current input wiring

The app constructs one pack block and feeds it one pack-current input:

- `app.py:374` constructs `ParallelPackBlock`
- `app.py:379` wires `Connection(current_source_local[0], parallel_pack_local[0])`

This is signal routing for one commanded pack current, not a representation of physical circuit nodes.

### Cell voltages are logged independently

The simulation engine reads each cell voltage independently and stores them separately:

- `simulation_engine.py:989` reads `va = float(pack_block.cell_a.get_voltage())`
- `simulation_engine.py:990` reads `vb = float(pack_block.cell_b.get_voltage())`
- `simulation_engine.py:997` appends `va` to `result.va_trace`
- `simulation_engine.py:998` appends `vb` to `result.vb_trace`

This is observability only. It does not enforce a common-node condition.

### Rest forces pack current to zero

The rest interval implementation explicitly zeros the source current:

- `simulation_engine.py:353` sets `current_source.current = 0.0`

The rest diagnostics also record zero-pack-current behavior after the interval:

- `simulation_engine.py:396` stores `pack_current_after_rest_a`
- `simulation_engine.py:398` stores `max_abs_pack_current_during_rest_a`

Combined with the current-split law above, rest cannot create branch balancing current in the current architecture.

### Evidence that branch currents become zero by construction when `i_pack = 0`

The governing branch-current equations are linear in `i_pack`:

- `parallel_pack_block.py:97`
- `parallel_pack_block.py:98`

Therefore:

- If `i_pack = 0`, then `i_a = 0`
- If `i_pack = 0`, then `i_b = 0`

That means a higher-voltage cell cannot discharge into a lower-voltage cell during rest in the current model.

## C. Required True Parallel 2P Physics

Minimum target model for two cells in parallel:

Unknowns:

- `ia`
- `ib`
- `vbus`

Equations:

- `ia + ib = i_pack`
- `vbus = va - ia * rc_a`
- `vbus = vb - ib * rc_b`

Where:

- `va` and `vb` are cell terminal, open-circuit, or effective terminal voltages returned by each cell model at the current state
- `rc_a` and `rc_b` are branch, contact, or interconnect resistances
- `vbus` is the shared parallel bus voltage

Important invariant:

- `va - ia * rc_a ≈ vb - ib * rc_b ≈ vbus`

The model should not incorrectly require raw `va ≈ vb` unless branch/contact resistance is zero.

## D. Rest Equalization Requirement

For rest:

- `i_pack = 0`
- If `va != vb`, then `ia` and `ib` should be nonzero and opposite sign
- The higher-voltage branch should discharge into the lower-voltage branch
- SOC divergence should decrease during rest

Acceptance test:

Initial condition:

- Cell A SOC = 100%
- Cell B SOC = 80%
- `i_pack = 0`
- rest = 30 minutes

Expected behavior:

- `ia = -ib`
- `ia` or `ib` must be nonzero if `va != vb`
- `SOC_A` should decrease
- `SOC_B` should increase
- SOC gap should shrink

This is the primary benchmark for deciding whether the new architecture represents true parallel behavior.

## E. PathSim Feasibility

Audit of the installed PathSim package and current repo indicates that the simulator can host the required equations, but not through `Connection` alone.

Observed primitives in the installed package:

- `Function`
- `AlgebraicConstraint`
- `SemiExplicitDAE`
- `FullyImplicitDAE`
- `Simulation` algebraic-loop support
- `Connection`

Clarifications from the audit:

- `Connection` routes signals from source ports to target ports.
- `Connection` does not itself create physical circuit nodes.
- True node-voltage physics must be explicitly modeled through equations or inside a custom block.

Interpretation:

- PathSim appears capable of hosting algebraic constraints and algebraic loops.
- That makes a true 2P network model feasible.
- The current limitation is the custom pack abstraction, not the existence of a fundamental PathSim blocker.

## F. Recommended Architecture

Preferred initial implementation approach:

Create a new custom block:

- `TrueParallelPackBlock`

Initial scope:

- 2P only
- explicit branch/contact resistance
- solve `ia`, `ib`, and `vbus` per timestep
- support `i_pack = 0` rest equalization
- keep PyBaMM cell wrappers unchanged
- do not change aging model
- do not change solver settings
- do not implement 2S2P or 3S2P yet

Recommended reasoning:

- This keeps ownership of pack-coupling physics in one place.
- It avoids overloading `Connection` with physical meaning it does not have.
- It avoids introducing aging-model changes before the network model itself is validated.
- It provides a narrow POC surface for 2P behavior before any broader architecture work.

Initial implementation note:

- If `va` and `vb` are treated as known over one update, the 2P equations can be solved directly each timestep.
- If the cell voltage response must depend on the solved current more tightly, the block can later be upgraded to a small nonlinear per-step solve.

## G. Validation Gates

Gate 1: Static design review only.

Gate 2: Rest equalization smoke test.

- Case: Cell A 100% SOC, Cell B 80% SOC, `i_pack = 0`, rest 30 minutes
- Pass condition: nonzero balancing current and shrinking SOC gap

Gate 3: 5.0 Ah / 4.9 Ah capacity mismatch, 2 full cycles.

Gate 4: 5.0 Ah / 4.5 Ah capacity mismatch, 2 full cycles.

Gate 5: Only after Gates 2 to 4 pass, consider 10-cycle or 50-cycle aging tests.

## H. Explicit Non-Goals

Do not:

- implement aging-aware resistance formula using LLI / SEI / LAM yet
- switch current-sharing owner to `get_effective_resistance()`
- tune degradation coefficients
- change PyBaMM degradation options
- build 2S2P / 3S2P
- run long aging simulations
- modify `main`
