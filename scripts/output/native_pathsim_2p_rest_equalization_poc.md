# Native PathSim 2P Rest Equalization PoC

## Objective
Build the smallest PoC where two PyBaMM cell wrappers are coupled only through
native PathSim algebraic primitives and verify rest-time balancing at `Ipack=0`.

## Electrical Contract Check (`PyBaMMCellModel`)
Observed contract from code inspection:
- True input: imposed current via `update(current, dt)`.
- True outputs: `get_voltage()`, `get_soc()`, `get_capacity()`, `get_resistance()`.
- Solver orientation: current-driven cell stepping (no voltage-input solve API).
- Implication: branch currents must be solved externally by pack/coupling algebra,
  then applied back to each cell through `update(current, dt)`.

## PoC Setup
- Cell A: `capacity=5.0 Ah`, `initial_soc=100%`
- Cell B: `capacity=5.0 Ah`, `initial_soc=80%`
- `Ipack = 0 A` for all steps
- `RcA = 0.100000 ohm`, `RcB = 0.100000 ohm`
- Horizon: short run only

Solved each step with native PathSim `AlgebraicConstraint`:
1. `Ia + Ib = Ipack`
2. `Vbus = Va - Ia*RcA`
3. `Vbus = Vb - Ib*RcB`

## Key Results
Initial step:
- `Va = 4.198135113 V`
- `Vb = 4.042080001 V`
- `Ia = 0.780275557 A`
- `Ib = -0.780275557 A`
- `Ia + Ib = 0.000000000e+00 A`

Final step:
- `Va = 4.164721160 V`
- `Vb = 4.065116276 V`
- `Ia = 0.498024419 A`
- `Ib = -0.498024419 A`
- `Ia + Ib = 0.000000000e+00 A`

Run-level checks:
- `max(|Ia|) = 0.780275557 A`
- `max(|Ib|) = 0.780275557 A`
- `max(|KCL residual|) = 0.000e+00 A`
- `max(|KVL residual|) = 4.263e-14 V`

## Interpretation
- Non-zero equal-and-opposite branch currents are present at `Ipack=0` when
  `Va != Vb`, confirming spontaneous balancing behavior.
- This PoC demonstrates that native PathSim algebraic constraints can provide
  the coupling solve while PyBaMM cells remain current-driven dynamic elements.

## What Is Proven
1. Current-driven PyBaMM wrappers can participate in a coupled 2P solve if
   branch currents are solved externally each step.
2. Native PathSim algebraic residual solve can enforce KCL/KVL closure in 2P.
3. Rest-time balancing current emerges without ParallelPackBlock/TrueParallelPackBlock.

## What Is Not Yet Proven
1. Long-horizon dynamic fidelity and robustness across broad operating envelopes.
2. Final production architecture decisions for larger topologies.
3. Coupled validation against trusted reference trajectories beyond this short PoC.

## Artifacts
- CSV: `scripts/output/native_pathsim_2p_rest_equalization_poc.csv`
