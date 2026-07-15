# PhysicalParallelCouplingBlock v1 Feasibility Study (Implementation Phase 0)

## Scope And Guardrails

This document is planning only.

- No model implementation in this phase.
- No replacement of current DiagnosticParallelApproximationBlock.
- No changes to [true_parallel_pack_block.py](true_parallel_pack_block.py).
- No changes to [simulation_engine.py](simulation_engine.py).
- No changes to Gate 3 to Gate 7 scripts.
- No physical-validity claim from current evidence.

Inputs used:

- [true_parallel_physical_model_design.md](true_parallel_physical_model_design.md)
- [true_parallel_voltage_variable_audit.md](true_parallel_voltage_variable_audit.md)

## 1) Minimum State Ownership

The minimum ownership proposal for PhysicalParallelCouplingBlock v1 is below.

| Variable | Owner | Lifecycle | Notes |
|---|---|---|---|
| OCV_A | Cell model interface | Read per solve step | Must be explicitly defined as open-circuit potential proxy at current cell state |
| OCV_B | Cell model interface | Read per solve step | Same definition policy as OCV_A |
| CellInternalVoltage_A | Cell model interface or derived estimator | Read/estimate per solve step | Represents electrochemical loaded internal state before path drop |
| CellInternalVoltage_B | Cell model interface or derived estimator | Read/estimate per solve step | Same policy as CellInternalVoltage_A |
| BusVoltage | Coupling block algebraic state | Solved every step | Shared node state of parallel bus |
| BranchCurrent_A | Coupling block algebraic state | Solved every step | Positive = discharge from cell A to bus |
| BranchCurrent_B | Coupling block algebraic state | Solved every step | Positive = discharge from cell B to bus |
| PackCurrent | External input | Provided every step | Constraint from current source/control layer |

Ownership principle:

- Cell electrochemical states belong to cell submodels.
- Bus and branch currents belong to coupling algebra.
- Diagnostics are derived products and must be tagged by sampling phase.

## 2) Variable Availability Trace

Availability categories:

- Available directly from PyBaMM
- Available indirectly
- Requires estimation
- Not currently available

| Variable | Availability Status | Rationale |
|---|---|---|
| OCV_A | Requires estimation (current codebase) | Current workflow uses proxy reconstruction from SOC in Gate 6 and Gate 7; no standardized direct OCV export path is fixed in interfaces |
| OCV_B | Requires estimation (current codebase) | Same as OCV_A |
| CellInternalVoltage_A | Not currently available (as named quantity) | Current interfaces expose get_voltage and SOC but do not expose a distinct internal-voltage state variable |
| CellInternalVoltage_B | Not currently available (as named quantity) | Same as CellInternalVoltage_A |
| BusVoltage | Available indirectly | Computed algebraically in coupling block outputs/history; not provided as a native PyBaMM state |
| BranchCurrent_A | Available indirectly | Solved in coupling block and logged in diagnostics/history |
| BranchCurrent_B | Available indirectly | Solved in coupling block and logged in diagnostics/history |
| PackCurrent | Available indirectly | Provided by current source/control input path, available at block input/logged traces |

Reviewer-safe note:

- “Available indirectly” means present through current coupling/diagnostic logic, not as a native physical state from PyBaMM.

## 3) Candidate Solve Sequence (Planning Only)

Target step order for PhysicalParallelCouplingBlock v1:

Step 1: Read external and cell-provided inputs

- Read PackCurrent.
- Read cell state outputs needed for coupling (at minimum SOC and loaded terminal signal).
- Read or estimate OCV_A and OCV_B.

Step 2: Build physical coupling terms

- Build/estimate eta_A and eta_B terms or equivalent internal-voltage representation.
- Assemble path terms Rpath_A and Rpath_B for this step.

Step 3: Solve algebraic bus-node equations

- Solve the coupled set for BusVoltage, BranchCurrent_A, BranchCurrent_B under:
  - OCV_A - eta_A - Ia*Rpath_A = Vbus
  - OCV_B - eta_B - Ib*Rpath_B = Vbus
  - Ia + Ib = Ipack

Step 4: Update cell dynamics using solved branch currents

- Apply BranchCurrent_A to cell A and BranchCurrent_B to cell B updates.
- Preserve explicit timing semantics (pre-solve vs post-update variables).

Step 5: Store diagnostics with phase tags

- Persist pre-solve values, solved algebraic states, and post-update values separately.
- Compute derived diagnostics:
  - delta_OCV
  - delta_terminal_voltage
  - KCL residual
  - bus-equation residual
  - rest equalization metrics

## 4) Two Implementation Paths

### Option A: Algebraic External Coupling

Concept:

- Keep cell models largely unchanged.
- Add an external algebraic layer that estimates required internal terms and solves bus-node currents/voltage each step.

Pros:

- Lower integration friction with current architecture.
- Faster to prototype and compare against DiagnosticParallelApproximationBlock baselines.
- Easier rollback if numerical issues appear.

Cons:

- Internal electrochemical terms may remain partially estimated rather than natively exposed.
- Risk of continuing variable-meaning ambiguity if interface contract is not strict.

Expected complexity:

- Medium.

### Option B: True Coupled Bus-Node Formulation

Concept:

- Introduce a tighter coupled formulation where bus-node constraints are explicit first-class states with stronger coupling semantics to cell-model quantities.

Pros:

- Better physical interpretability.
- Clearer mapping between equations and variable ownership.
- Stronger reviewer confidence path once validated.

Cons:

- Higher implementation and numerical complexity.
- Greater dependency on PyBaMM variable access and synchronization details.
- Higher debugging and performance risk in early iterations.

Expected complexity:

- Medium to high.

## 5) Risk Review

### Numerical Stability Risks

- Algebraic solve ill-conditioning when path terms are small or highly imbalanced.
- Oscillation/chatter risk around rest/charge transitions if variable sampling phases are mixed.
- Convergence fragility if estimated internal terms are noisy.

### PyBaMM Interface Risks

- Missing direct API for required physical variables (explicit OCV/internal-voltage terms).
- Ambiguity in what current get_voltage semantics represent at each point in step lifecycle.
- Reinitialize transitions may alter interpretation if not phase-tagged consistently.

### State Synchronization Risks

- Pre-solve and post-update values can be mixed unintentionally in diagnostics.
- Cell and coupling states may become temporally misaligned without strict update contract.
- Rest boundary snapshots may conflict with step-history values unless timing tags are mandatory.

### Performance Risks

- Additional per-step estimation/solve overhead versus current approximation.
- Increased logging volume from phase-tagged diagnostics.
- Potential runtime growth under tighter coupling or iterative algebraic solves.

## 6) Minimum Validation Plan (Pre-Aging)

Validation scope before any long-cycle or aging work:

- Capacities only:
  - 5.0/5.0
  - 5.0/4.9
  - 5.0/4.5
- Symmetric Rc only.
- Short runs only (no aging runs).

Proposed minimum matrix:

- Operating regions:
  - High-SOC first-rest entry band
  - Low-SOC first-rest entry band
- For each capacity pair and region:
  - Capture first-rest boundary and first-rest block metrics.

Required outputs per run:

- Core variables (phase-tagged):
  - OCV_A, OCV_B
  - CellInternalVoltage_A, CellInternalVoltage_B (or explicit proxy label if unavailable)
  - BusVoltage
  - BranchCurrent_A, BranchCurrent_B
  - PackCurrent
- Derived diagnostics:
  - delta_OCV
  - delta_terminal_voltage
  - rest equalization metrics
  - max KCL residual
  - max bus residual

Reviewer-safe acceptance framing:

- Acceptance in this phase is feasibility and observability quality, not physical validation.
- Residual pass is necessary for consistency, but insufficient for physical-accuracy claims.

## Implementation-Readiness Decision Gate (Phase 0 Exit)

Phase 0 can be considered complete when all of the following are true:

- Variable taxonomy is finalized and unambiguous.
- Availability gaps are explicitly mapped to either direct extraction or documented estimation.
- Solve sequence and timing semantics are frozen in a design contract.
- Option A/B selection is made with risk rationale.
- Minimum short-run validation matrix and required outputs are agreed.

At that point, implementation can proceed to Phase 1 without modifying existing diagnostic block workflows.
