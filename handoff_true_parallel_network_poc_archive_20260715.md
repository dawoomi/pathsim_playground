# Handoff Note: True Parallel Network PoC Archive

## Purpose Of This Branch
This branch explored whether a true parallel-cell electrical behavior can be represented in the current project architecture.
The main question was whether balancing current can emerge naturally at rest when branch voltages differ, instead of forcing branch currents from pack-current splitting logic.

## Equalization Model Used
Three comparison levels were investigated:

1. Existing current-splitter pack behavior
- Branch currents are computed from external pack current split.
- At Ipack = 0, branch currents collapse to zero.

2. Explicit 2P algebraic coupling PoC
- Network equations used:
  - Va - Ia * RcA - Vbus = 0
  - Vb - Ib * RcB - Vbus = 0
  - Ia + Ib - Ipack = 0
- Unknowns solved per step: Ia, Ib, Vbus.
- Supports balancing-current emergence during rest in mismatch cases.

3. Native PathSim AlgebraicConstraint coupling
- Native PathSim primitives only: Constant, AlgebraicConstraint, Connection, Simulation.
- PyBaMM cell wrappers remained current-driven dynamics.
- Coupling solve produced branch currents and bus voltage externally each step.

## Key Findings
- Native PathSim algebraic residual solving can represent spontaneous balancing current at Ipack = 0 when Va != Vb.
- Gate 3A dynamic rest validation passed electrical checks:
  - opposite-sign branch currents under mismatch,
  - near-zero KCL residual,
  - near-zero KVL/bus residual,
  - stable short-horizon dynamic behavior.
- Gate 3B (5.0Ah vs 4.9Ah, 2 full cycles with rest) completed all requested phases.
- Gate 3B reported zero max-cycle-time terminations in the tested setup.
- Rest-window audit showed electrical-network consistency across windows, with SOC equalization interpretation mixed and phase-local.

## Known Limitations
- This work is PoC/research level, not production integration.
- PyBaMMCellModel is current-driven; it does not expose a direct voltage-imposed coupled solver interface.
- Some rest-window interpretations are sensitive to very small voltage/current magnitudes near numerical noise floor.
- Phase-local extraction for final rest-end snapshots may require refinement for cleaner reporting.
- No extension to larger topologies (2S2P/3S2P) was attempted.
- No long-cycle aging validation was performed as part of this PoC track.

## Why This Work Is Being Archived
- The branch achieved its immediate research objective: proving native PathSim-based algebraic coupling feasibility for 2P equalization behavior.
- A clean next branch is needed to start from main and run a focused architecture-first track for direct PathSim node-coupled cell-block behavior without carrying exploratory artifacts.
- Preserving this branch unchanged provides a stable prototype reference and evidence trail for future comparison.
