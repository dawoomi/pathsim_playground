# True Parallel Pack Design Review

## Purpose

This document reviews the current `ParallelPackBlock`, derives the minimum equations for a true 2P electrical network, evaluates whether PathSim can support that formulation, and recommends a proof-of-concept architecture.

Scope is intentionally narrow:

- 2P only
- no aging-aware resistance
- no degradation-model changes
- no 2S2P or larger pack topology
- no implementation in this review

## 1. Current Implementation Limitations

The current `ParallelPackBlock` is a pack-current splitter, not a true parallel-network solver.

### What it does today

The current sharing rule is documented and implemented directly in [parallel_pack_block.py](/home/dahong/work/pathsim_playground/parallel_pack_block.py#L26):

- `IA = Ipack * (RB / (RA + RB))`
- `IB = Ipack * (RA / (RA + RB))`

The actual branch current assignment occurs in [parallel_pack_block.py](/home/dahong/work/pathsim_playground/parallel_pack_block.py#L97) and [parallel_pack_block.py](/home/dahong/work/pathsim_playground/parallel_pack_block.py#L98).

The app wiring provides one external pack-current command into one pack block, as shown in [app.py](/home/dahong/work/pathsim_playground/app.py#L374) and [app.py](/home/dahong/work/pathsim_playground/app.py#L379).

The simulation engine records each cell voltage independently, as shown in [simulation_engine.py](/home/dahong/work/pathsim_playground/simulation_engine.py#L989), [simulation_engine.py](/home/dahong/work/pathsim_playground/simulation_engine.py#L990), [simulation_engine.py](/home/dahong/work/pathsim_playground/simulation_engine.py#L997), and [simulation_engine.py](/home/dahong/work/pathsim_playground/simulation_engine.py#L998).

During rest, the engine explicitly forces the external pack current command to zero in [simulation_engine.py](/home/dahong/work/pathsim_playground/simulation_engine.py#L353).

### What it cannot represent

Because both branch currents are explicit functions of `Ipack`, the current model cannot represent these behaviors when `Ipack = 0`:

- cell-to-cell balancing current
- cross charging during rest
- voltage equalization caused by internal circulating current
- a common bus node enforced through electrical constraints

That limitation is structural, not a tuning issue.

### Why the limitation is fundamental

Given the current equations:

- `Ia = Ipack * (Rb / (Ra + Rb))`
- `Ib = Ipack * (Ra / (Ra + Rb))`

if `Ipack = 0`, then by construction:

- `Ia = 0`
- `Ib = 0`

Therefore the model cannot produce spontaneous balancing current even if cell voltages differ. This blocks realistic simulation of:

- capacity mismatch response
- rest-time equalization
- current divergence under parallel coupling
- aging divergence studies that depend on physically meaningful branch-current evolution

## 2. Mathematical Formulation For A True 2P Network

### Unknowns

The minimum unknown set for a true 2P electrical network is:

- `Ia`
- `Ib`
- `Vbus`

### Required constraints

For two cells connected in parallel through branch/contact resistances `RcA` and `RcB`, the minimum equations are:

- `Ia + Ib = Ipack`
- `Vbus = Va - Ia * RcA`
- `Vbus = Vb - Ib * RcB`

Where:

- `Va` is the terminal or effective terminal voltage returned by cell A at its current state
- `Vb` is the terminal or effective terminal voltage returned by cell B at its current state
- `RcA` is the branch/contact/interconnect resistance for cell A
- `RcB` is the branch/contact/interconnect resistance for cell B
- `Vbus` is the shared parallel bus voltage

The correct physical invariant is:

- `Va - Ia * RcA ≈ Vb - Ib * RcB ≈ Vbus`

Raw `Va ≈ Vb` is not the right requirement unless both branch/contact resistances are zero.

### Closed-form 2P solution

For the 2P proof of concept, if `Va` and `Vb` are treated as known during one pack update, the unknowns can be solved directly.

From:

- `Ib = Ipack - Ia`

substitute into the bus-voltage equality:

- `Va - Ia * RcA = Vb - (Ipack - Ia) * RcB`

which gives:

- `Ia = (Va - Vb + Ipack * RcB) / (RcA + RcB)`
- `Ib = (Vb - Va + Ipack * RcA) / (RcA + RcB)`

and then:

- `Vbus = Va - Ia * RcA`

equivalently:

- `Vbus = (Va * RcB + Vb * RcA - Ipack * RcA * RcB) / (RcA + RcB)`

This is enough for a first proof of concept if cell voltages are sampled once per timestep and treated as fixed over that local solve.

### Rest case behavior

When `Ipack = 0`, the equations reduce to:

- `Ia = (Va - Vb) / (RcA + RcB)`
- `Ib = (Vb - Va) / (RcA + RcB)`
- `Ib = -Ia`

This is the missing behavior in the current architecture. If `Va != Vb`, branch currents become nonzero and opposite in sign even during rest.

## 3. PathSim Feasibility Assessment

### What the PathSim audit shows

The installed PathSim package exposes primitives relevant to this problem:

- `Function`
- `AlgebraicConstraint`
- `SemiExplicitDAE`
- `FullyImplicitDAE`
- algebraic-loop support inside `Simulation`

The earlier package audit also confirmed that `Connection` is signal routing only. It does not create physical circuit nodes by itself.

### Implication for this problem

PathSim is not the blocker. The current pack abstraction is the blocker.

PathSim appears capable of representing the required equations, but the electrical-node constraints must be stated explicitly in equations or encapsulated inside a custom block.

### Assessment of individual primitives

#### `Function`

Useful for purely algebraic transformations when all inputs are known and outputs are direct functions of those inputs.

Fit for this problem:

- good for explicit helper calculations
- not sufficient by itself for unknown solving when `Ia`, `Ib`, and `Vbus` are implicit unknowns

#### `AlgebraicConstraint`

Suitable for solving a nonlinear algebraic system for internal unknowns.

Fit for this problem:

- can represent the 2P unknown solve in principle
- can solve scalar or vector residual systems
- better suited if the pack equations are expressed as a residual in unknowns `[Ia, Ib, Vbus]`

Constraint:

- this block is intended for purely algebraic residual evaluation
- using it directly around stateful cell stepping logic would be risky if cell updates are triggered during repeated algebraic iterations

#### `SemiExplicitDAE` and `FullyImplicitDAE`

These are relevant if the proof of concept grows into a tighter coupled dynamic-algebraic formulation.

Fit for this problem:

- technically capable of representing mixed dynamic and algebraic structure
- likely unnecessary for the first 2P proof of concept
- introduce extra complexity before the basic rest-equalization benchmark is validated

#### Algebraic feedback loops in `Simulation`

PathSim supports algebraic-loop resolution, so a network-style formulation is feasible at the simulator level.

Constraint:

- algebraic loops involving stateful battery wrapper updates are harder to reason about and may multiply expensive evaluations
- that is a poor first move when the immediate goal is a minimal, testable 2P proof of concept

### Feasibility conclusion

A true 2P network model is feasible in PathSim.

The recommended first step is not to build a fully distributed algebraic-loop network out of generic primitives. The recommended first step is to contain the network solve inside a custom pack block with a narrow, explicit contract.

## 4. Recommended Architecture

### Preferred approach

Create a new custom block:

- `TrueParallelPackBlock`

### Initial responsibilities

The proof-of-concept block should:

- accept external `Ipack`
- query `Va` and `Vb` from the two cell models
- use explicit `RcA` and `RcB`
- solve `Ia`, `Ib`, and `Vbus` each timestep
- update each cell with its solved branch current
- emit branch currents and SOC outputs at minimum

### Why this is the best first architecture

It isolates pack-coupling physics in one place and avoids assigning physical meaning to `Connection` that PathSim does not provide.

It also preserves current PyBaMM wrappers and degradation configuration unchanged, which is important because the immediate research question is network realism, not aging-model refinement.

### Suggested POC ownership boundary

For the first proof of concept:

- keep cell models as suppliers of voltage/state/resistance-like observables
- keep branch-contact resistances owned by the pack block
- keep rest behavior driven by the existing simulation engine schedule
- change only the pack-coupling law

### Alternative approach not recommended first

An alternative would be to express the whole 2P node solve using `AlgebraicConstraint` or a DAE block plus feedback connections between generic blocks.

That is possible in principle, but it is not the preferred first step because:

- it increases graph complexity
- it obscures ownership of the pack equations
- it risks repeated expensive evaluation of stateful cell wrappers inside algebraic iterations
- it makes debugging harder before the basic physics is validated

## 5. Implementation Risks

### Voltage definition risk

The block needs a clear definition of `Va` and `Vb`.

Potential ambiguity:

- open-circuit voltage
- terminal voltage from last solved state
- effective terminal voltage under current perturbation

If the chosen voltage does not match the intended branch-current solve, the equalization behavior may look plausible but still be physically inconsistent.

### Time-splitting consistency risk

The simplest proof of concept treats `Va` and `Vb` as known over one pack update, solves branch currents, then advances cell states.

Risk:

- this is only a first-order coupling strategy
- if cell voltage changes sharply within one timestep, solved branch current may lag the true coupled solution

This is acceptable for a proof of concept but should be made explicit.

### Small-resistance sensitivity risk

If `RcA + RcB` is very small, balancing current can become very large.

Risks:

- numerical instability
- unrealistic current spikes
- timestep sensitivity

The design should include positivity floors and explicit parameter sanity checks.

### Sign convention risk

The pack block, simulation engine, and cell wrappers must use one consistent current sign convention. A wrong sign convention would invert balancing flow and corrupt SOC updates.

### Misattribution risk

If the new block improves rest equalization but mismatch-cycle failures remain, that does not mean the network model failed. It may expose separate issues in termination logic, timestep choice, or cell-state propagation.

## 6. Validation Plan

### Gate 1: Static design review

Review the equations, sign conventions, voltage definition, and scope boundaries before coding.

### Gate 2: Rest equalization smoke test

Initial condition:

- Cell A SOC = 100%
- Cell B SOC = 80%
- `Ipack = 0`
- rest duration = 30 minutes

Expected results:

- `Ia = -Ib`
- at least one branch current is nonzero when `Va != Vb`
- higher-voltage branch discharges into lower-voltage branch
- `SOC_A` decreases
- `SOC_B` increases
- SOC gap shrinks over the interval

This is the primary proof that the model has crossed from current splitting into true parallel-network behavior.

### Gate 3: Mild capacity mismatch

Case:

- 5.0 Ah / 4.9 Ah
- 2 full cycles

Goal:

- verify stable multi-cycle execution under small mismatch
- confirm rest periods do not force branch currents to zero by construction

### Gate 4: Larger capacity mismatch

Case:

- 5.0 Ah / 4.5 Ah
- 2 full cycles

Goal:

- determine whether the new network model removes or reduces the previously observed nonphysical behavior

### Gate 5: Only after Gates 2 to 4 pass

Consider longer aging runs only after the true 2P behavior is validated.

Out of scope until then:

- aging-aware current-sharing logic
- degradation-coefficient tuning
- larger pack architectures

## 7. Recommendation

Proceed with a `TrueParallelPackBlock` proof of concept for 2P only.

Do not begin by changing aging or degradation logic. Do not begin by building larger topologies. The next technical question is narrower: can the pack layer enforce a real shared-bus electrical constraint and produce balancing current at rest.

That question is well-posed, PathSim appears capable of supporting it, and the cleanest first implementation surface is a dedicated pack block rather than a distributed algebraic network of generic blocks.
