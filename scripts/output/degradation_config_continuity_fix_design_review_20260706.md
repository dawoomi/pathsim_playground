# Architecture Review Only: Degradation Configuration Continuity Fix Design

Date: 2026-07-06
Scope: Design-only remediation plan for degradation option continuity across cycle-boundary reinitialization.
Constraint: No implementation, no solver changes, no parameter/coefficient changes.

## 1. Root Cause Trace

### Observed Runtime Evidence
From boundary validation snapshots (S0 vs S2):
- `SEI`: `('reaction limited', 'none')` -> `none`
- `loss of active material`: `reaction-driven` -> `none`
- Submodel identity changes:
  - `SEIGrowth` -> `NoSEI`
  - `LossActiveMaterial` -> `Constant`

Artifact references:
- [validation_h2_reinit_continuity.md](validation_h2_reinit_continuity.md)
- [scripts/output/validation_h2_reinit_continuity_snapshot.json](scripts/output/validation_h2_reinit_continuity_snapshot.json)

### Exact Call Chain
1. Experiment script constructs degradation-enabled model:
- [scripts/run_full_cycle_aging_experiment_50cycles.py](scripts/run_full_cycle_aging_experiment_50cycles.py#L167)
- [scripts/run_full_cycle_aging_experiment_50cycles.py](scripts/run_full_cycle_aging_experiment_50cycles.py#L192)

2. Experiment helper explicitly builds DFN with degradation options:
- [scripts/run_full_cycle_aging_experiment_50cycles.py](scripts/run_full_cycle_aging_experiment_50cycles.py#L49)

3. Simulation runs full-cycle events and triggers lifecycle transition at cycle boundary:
- [simulation_engine.py](simulation_engine.py#L1623)
- [simulation_engine.py](simulation_engine.py#L1629)

4. Reinitialize routine rebuilds DFN using default constructor:
- [pybamm_cell_model.py](pybamm_cell_model.py#L341)
- [pybamm_cell_model.py](pybamm_cell_model.py#L352)

5. Rebuilt model applies parameter overrides but does not replay degradation options:
- [pybamm_cell_model.py](pybamm_cell_model.py#L355)
- [pybamm_cell_model.py](pybamm_cell_model.py#L360)

### Where Options Are Lost
Degradation options are lost at DFN reconstruction inside `reinitialize_from_final_solution`, where `pybamm.lithium_ion.DFN()` is called without the previously configured degradation options.

## 2. Ownership Analysis

### Current Ownership Is Split (Problem)
- Experiment scripts currently own initial degradation-option injection.
- `PyBaMMCellModel` owns lifecycle/reinitialize behavior.
- `simulation_engine` owns when lifecycle transitions happen.

This split causes configuration drift: initialization path and reinitialization path are not configuration-equivalent.

### Required Ownership Decision (Exactly One Owner)
Single owner should be: `PyBaMMCellModel`.

Reason:
- It is the only component that owns both model construction and model reconstruction lifecycle.
- `simulation_engine` should remain orchestration-only and model-agnostic.
- Experiment scripts should declare intent, but model lifecycle fidelity must be enforced inside model wrapper.

## 3. Design Alternatives

### Option A: Persist degradation options inside model instance
Concept:
- Store degradation options in instance state and use them for both initial DFN build and reinitialize DFN rebuild.

Pros:
- Smallest conceptual change.
- Minimal runtime overhead.
- Keeps lifecycle behavior intact.

Cons:
- Implicit state can become hard to audit if not structured.
- Risk of partial persistence if not centralized with all model-build inputs.

Risk:
- Medium (state drift risk if multiple code paths still build DFN differently).

Complexity:
- Low.

Expected impact:
- High probability of restoring option continuity at boundary.

### Option B: Persist a formal degradation configuration object and replay during reinitialize
Concept:
- Create a single immutable model-configuration payload (options + parameter set ID + overrides + input current wiring metadata) owned by `PyBaMMCellModel`.
- Use one internal builder function for both initial build and reinitialize build.

Pros:
- Strongest configuration integrity.
- Single source of truth for model build semantics.
- Easiest to audit and extend.
- Reduces future drift between initialization and reinitialization paths.

Cons:
- Slightly higher implementation effort than Option A.
- Requires disciplined migration to one builder path.

Risk:
- Low to medium (mostly integration risk, low conceptual risk).

Complexity:
- Medium.

Expected impact:
- Very high. Best chance to preserve degradation options, diagnostics, and lifecycle consistency.

### Option C: Avoid DFN reconstruction entirely and preserve model configuration by avoiding reinitialize
Concept:
- Continue stepping from existing solution across boundaries, no model rebuild.

Pros:
- Eliminates rebuild-time option drift by design.

Cons:
- Conflicts with existing lifecycle intent that avoids reusing event-terminated solution directly.
- Elevated risk of reintroducing prior boundary instability/failure modes.
- Harder to guarantee robust long-run event handling.

Risk:
- High.

Complexity:
- Medium to high.

Expected impact:
- Uncertain; may fix continuity but may regress cycle-boundary stability.

## 4. Recommended Design

Recommended: Option B.

### Recommendation Summary
Adopt a single, canonical model-build contract owned by `PyBaMMCellModel`, and replay the exact same configuration object in both:
- Initial model construction path.
- Reinitialize-from-final-solution path.

### Why Option B
It best satisfies all required preservation constraints simultaneously:
- Preserve degradation options.
- Preserve current carry-over behavior (reinitialize still used).
- Preserve throughput continuity (state carry-over remains through `set_initial_conditions_from`).
- Preserve existing diagnostics (no change to variable extraction interface required).
- Preserve experiment report generation (downstream artifact schema unchanged).

### Non-goals for this design
- No change to solver policy.
- No change to charge/discharge control policy.
- No change to chemistry parameter values or degradation coefficients.

## 5. Validation Plan (Post-Implementation)

Validation phases below define required proof after implementation.

### Phase 1: 2-cycle boundary validation (S0/S1/S2/S3)
Required checks:
- S0 vs S2 option subset equality for each cell:
  - `SEI`
  - `loss of active material`
  - `lithium plating`
  - cracking-related options if present
- S0 vs S2 degradation submodel identity equality:
  - SEI submodels
  - active material submodels
- S1 -> S2 boundary continuity checks for:
  - `LLI [%]`
  - `LAM_ne [%]`
  - `LAM_pe [%]`
  - `Loss of capacity to negative SEI [A.h]`
  - `Resistance [Ohm]`

Success criteria:
- No degradation option downgrades from S0 to S2.
- No degradation submodel class downgrades (for example `SEIGrowth -> NoSEI`, `LossActiveMaterial -> Constant`).
- No artificial S1->S2 reset attributable to option loss.

### Phase 2: 10-cycle sanity validation
Required outputs:
- Full-cycle trace and delta artifacts for:
  - LLI
  - LAM
  - SEI capacity loss
  - Resistance

Success criteria:
- No cycle-boundary option discontinuity.
- No forced collapse-to-floor pattern immediately after first boundary.
- Diagnostics remain available without new unavailable reasons.
- Throughput remains monotonic as before.

### Phase 3: 50-cycle accelerated aging rerun
Required outputs:
- Same report/artifact set used in prior accelerated runs.
- Compare against baseline discontinuity signature.

Success criteria:
- Remove prior S0->S2 degradation-option/submodel mismatch.
- Eliminate cycle-1-to-cycle-2 degradation-configuration collapse signature.
- LLI/LAM/SEI trajectories remain physically consistent and continuity-preserving across boundaries.
- Existing reporting pipeline remains intact and schema-compatible.

## Final Architecture Decision

Use one owner (`PyBaMMCellModel`) and one canonical model-construction contract replayed at every reconstruction point.

This design directly addresses the validated root cause while preserving existing runtime workflow and reporting contracts.
