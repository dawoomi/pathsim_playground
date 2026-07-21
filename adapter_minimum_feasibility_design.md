# Minimum Adapter Feasibility Design

## Objective
Demonstrate the minimum coupling concept:

`Va, Vb -> PathSim algebraic solve -> Ia, Ib, Vbus -> PyBaMM update(current, dt) -> new Va, Vb`

without production-pack integration.

## Scope
- Minimum adapter proof only
- No production integration
- No current-splitter changes
- No degradation/aging work

## Data Flow
1. Read `Va_n`, `Vb_n` from current-driven PyBaMM wrappers.
2. Solve algebraic network unknowns with PathSim:
   - unknowns: `Ia_n`, `Ib_n`, `Vbus_n`
   - constraints:
     - `Ia_n + Ib_n = Ipack_n`
     - `Vbus_n = Va_n - Ia_n * RcA`
     - `Vbus_n = Vb_n - Ib_n * RcB`
3. Adapter applies solved currents to wrappers:
   - `cell_a.update(Ia_n, dt)`
   - `cell_b.update(Ib_n, dt)`
4. Read updated voltages `Va_{n+1}`, `Vb_{n+1}`.
5. Run next algebraic solve using updated voltages (feasibility check only).

## Adapter Responsibility (Minimum)
- Bridge PathSim solve outputs (`Ia`, `Ib`) to PyBaMM current inputs.
- Enforce ordering: sample -> solve -> apply -> re-sample.
- Compute KCL/KVL residual diagnostics.

## Single-Timestep Feasibility Plan
- Initial condition: `SOC_A > SOC_B` (100% vs 80%)
- `Ipack = 0`
- Symmetric contact resistances (`RcA = RcB = 0.1 ohm`)
- One update step with fixed `dt`
- Validate first solve conditions:
  - `Ia != 0`
  - `Ib != 0`
  - `sign(Ia) = -sign(Ib)`
  - KCL residual near zero
  - KVL residual near zero

## Expected Result
If all checks pass, conclude that current-driven PyBaMM wrappers can be embedded in a PathSim algebraic network through a minimal adapter layer.
