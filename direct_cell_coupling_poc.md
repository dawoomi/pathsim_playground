# Direct Cell Coupling PoC (Native PathSim Only)

## Research Question
Can PathSim model a true parallel battery network using only native cell blocks and native PathSim connections (no custom pack block), and does spontaneous balancing current emerge when `Ipack = 0`?

## Scope and Constraints
- No `TrueParallelPackBlock`
- No `PhysicalParallelCouplingBlock`
- Native PathSim primitives only (`Constant`, `AlgebraicConstraint`, `Connection`, `Simulation`)
- Two cells with different initial SOC:
  - Cell A: 100%
  - Cell B: 80%
- Pack current command fixed at zero (`Ipack = 0`)

## Minimal Algebraic Network
Unknowns solved by `AlgebraicConstraint`:
- `Ia` (branch current for cell A)
- `Ib` (branch current for cell B)
- `Vbus` (common parallel bus voltage)

Inputs provided by native constant sources:
- `Va` = Cell A terminal source voltage proxy (here: initial `get_voltage()`)
- `Vb` = Cell B terminal source voltage proxy (here: initial `get_voltage()`)
- `Ipack = 0`

Series path resistances (symmetric):
- `Ra = 0.1 ohm`
- `Rb = 0.1 ohm`

Residual equations:
1. `Va - Ia*Ra - Vbus = 0`
2. `Vb - Ib*Rb - Vbus = 0`
3. `Ia + Ib - Ipack = 0`

This is exactly the parallel-node closure for two Thévenin-like branches at fixed source voltages.

## Native PathSim Wiring
- `Constant(Va)` -> `AlgebraicConstraint` input 0
- `Constant(Vb)` -> `AlgebraicConstraint` input 1
- `Constant(Ipack)` -> `AlgebraicConstraint` input 2
- `AlgebraicConstraint` outputs `[Ia, Ib, Vbus]`
- Simulation executed with `Simulation(..., connections=[...])`

No custom pack logic is used.

## Execution Environment
- Command run in: `conda run -n pybamm`
- Workspace path added for local module import of `pybamm_cell_model`
- Cell model: `PyBaMMCellModel(capacity_ah=5.0, parameter_set='Chen2020')`

## Observed Results
Measured from the PoC run:

- `Va = 4.198135113 V`
- `Vb = 4.042080001 V`
- `Ia = 0.780275557 A`
- `Ib = -0.780275557 A`
- `Vbus = 4.120107557 V`
- `Ia + Ib = 0.000000000e+00 A` (KCL satisfied)

Interpretation:
- Currents are equal and opposite at `Ipack = 0`.
- Non-zero branch current magnitude appears solely from voltage mismatch (`Va != Vb`).
- This is spontaneous balancing current in the parallel network.

## Direct Answer
Yes. PathSim can represent a true parallel two-cell coupling using native blocks and native connections only, and spontaneous balancing current does emerge when `Ipack = 0` if source voltages differ.

## Caveat
This PoC is an algebraic operating-point demonstration (instantaneous closure). It does not yet include dynamic OCV/RC state evolution inside the PathSim graph itself.
