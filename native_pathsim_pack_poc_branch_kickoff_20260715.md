# Native PathSim Pack PoC Branch Kickoff

## Branch
feature/native-pathsim-pack-poc

## Objective
Verify whether PyBaMM current-driven cell wrappers embedded in a PathSim algebraic KCL/KVL node network can produce physically consistent current sharing and equalization behavior without relying on the existing current-splitter pack architecture.

This branch starts from current main and does not inherit the archived research branch implementation as active code.

## Clarified Scope: Direct Parallel Declaration vs Algebraic Network Coupling
Direct parallel declaration is not sufficient in the current codebase.

Current clarified findings:
- The existing PyBaMM cell wrapper is current-driven.
- In the existing current-splitter architecture, if `Ipack = 0` then `Ia = 0` and `Ib = 0`.
- Therefore SOC, OCV, or voltage mismatch alone does not create spontaneous equalization current in the current production-style architecture.
- PathSim can produce equalization only when branch/network equations are solved explicitly through KCL/KVL constraints.
- The previous `Ibal` formulation should be treated as an external PoC approximation of the algebraic network solution, not the final physics architecture.

Next research question:

Can the PyBaMM cell wrapper be converted or adapted into a voltage/node-coupled branch component whose branch current is solved by PathSim algebraic constraints?

## Architecture Review
The key architectural question is whether PyBaMM current-driven cell wrappers can be embedded inside a PathSim algebraic KCL/KVL node network, or whether they must remain externally solved current-driven components.

Core review points:
- What electrical variables a PyBaMM cell block can expose at the graph boundary.
- Whether the block can accept imposed current only, imposed voltage only, or a coupled algebraic interface.
- Whether PathSim native node constraints can close the pack equations without a custom pack-coupling block.
- Whether algebraic node coupling produces stable and physically interpretable current sharing.

## Minimal Test Topology
Phase 1 target topology:
- 2 parallel cells only
- Shared positive/negative electrical node representation in PathSim
- No ParallelPackBlock
- No TrueParallelPackBlock
- No production pack-splitter logic in the first architecture check

Candidate minimum experiment:
- Two cell voltage sources or PyBaMM voltage evaluators
- Per-branch contact resistance `RcA` and `RcB`
- Shared `Vbus` node
- Algebraic unknowns: `Ia`, `Ib`, `Vbus`
- Constraint equations:
	- `Ia + Ib = Ipack`
	- `Vbus = Va - Ia * RcA`
	- `Vbus = Vb - Ib * RcB`

## Validation Plan
1. Confirm block contract
- Identify true inputs and outputs of candidate PyBaMM cell blocks.
- Determine whether they can participate directly in a node-coupled algebraic network or only through current-driven wrapper adaptation.

2. Build minimal topology
- Create the smallest PathSim algebraic KCL/KVL-coupled 2P graph.
- Verify graph wiring and state update sequence.

3. Run short behavior checks only
- Case A: `Ipack = 0`, `SOC_A = SOC_B`
	- Expected: `Ia approx 0`, `Ib approx 0`, voltage gap approx 0
- Case B: `Ipack = 0`, `SOC_A > SOC_B`
	- Expected: `Ia` and `Ib` opposite sign, higher-voltage cell discharges, lower-voltage cell charges
- Case C: `Ipack > 0` discharge, `SOC_A != SOC_B`
	- Expected: total branch current satisfies KCL, current sharing follows voltage and resistance conditions
- Case D: `Ipack < 0` charge, `SOC_A != SOC_B`
	- Expected: total branch current satisfies KCL, branch current distribution remains physically consistent
- No long-cycle or aging campaign in this branch kickoff phase

4. Evaluate outcomes
- Current-sharing direction
- Equalization emergence under mismatch
- KCL/KVL consistency
- Numerical stability and interpretability

## Expected Observations
If algebraic KCL/KVL node-coupled behavior is feasible:
- branch currents should emerge from node equations rather than external split logic
- equalization current should appear naturally at rest when branch voltages differ
- current sharing should vary with branch state rather than remain fixed by pack-level proportional split

If not feasible:
- PyBaMM cell wrappers will likely remain current-driven only at the graph interface
- an external algebraic coupling layer may still be required
- the result will still be valuable as an architecture decision checkpoint

## Non-Goals For This Branch Kickoff
- No implementation beyond architecture review and planning
- Do not modify PyBaMM degradation model yet
- Do not introduce aging-aware resistance coupling yet
- Do not tune SOC equalization as a primary success metric
- Do not change production pack simulation code in this step
- No LLI/SEI/LAM-based resistance work
- No 2S2P or 3S2P expansion
- No merge into main from archived research branch
