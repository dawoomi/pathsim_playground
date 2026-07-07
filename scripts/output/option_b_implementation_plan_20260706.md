# Option B Implementation Planning (Design-to-Code Mapping Only)

**Invariant: Initial DFN Build and Reinitialized DFN Build must be configuration-equivalent. Only initial conditions may differ.**

Date: 2026-07-06
Scope: Implementation planning only for Option B (canonical degradation configuration replay across reinitialize).
Inputs:
- Architecture review: scripts/output/degradation_config_continuity_fix_design_review_20260706.md
- Validation evidence: validation_h2_reinit_continuity.md
- Validation evidence (raw): scripts/output/validation_h2_reinit_continuity_snapshot.json

Non-goals:
- No code changes in this document.
- No solver, policy, parameter, or coefficient changes.

## 1) Exact Files Requiring Modification

Primary (required):
1. pybamm_cell_model.py
- Reason: single owner target for canonical model configuration and lifecycle rebuild parity.
- Planned changes:
  - Introduce canonical configuration object storage.
  - Centralize DFN build path into one internal builder used by both initial init and reinitialize.
  - Ensure reinitialize replays identical options/inputs wiring/parameter overrides.

Migration Required (remove script-owned configuration):
2. scripts/run_full_cycle_aging_experiment_50cycles.py
- Goal: zero experiment script ownership of model construction/reconstruction configuration.
- Reason: script-side DFN reconstruction/injection caused ownership split and lifecycle drift.
- Planned changes:
  - Remove script-owned reconfigure ownership from steady-state path.
  - Keep script role as intent declaration only (options intent input), model owner executes build/rebuild/replay.

3. scripts/run_visible_aging_experiment_50cycles.py
- Goal: same as above (zero script ownership).
- Reason: same ownership split pattern as full-cycle script.
- Planned changes:
  - Migrate away from script-owned configuration/rebuild patterns.
  - Keep intent-only declaration and route configuration execution through model owner.

Optional (if needed for compatibility only):
4. simulation_engine.py
- Reason: expected to remain orchestration-only; no behavioral changes intended.
- Planned changes:
  - Prefer none.
  - At most, non-functional logging hook wiring if needed for boundary validation visibility.

No schema changes planned for:
- experiment_report.py
- simulation_engine.py result schema fields
- existing aging artifacts keys and CSV column structure

## 2) Current Model-Construction Paths

Path A: baseline model init in wrapper
- pybamm_cell_model.py::_initialize_dfn
- Constructs DFN via default constructor and parameter overrides.

Path B: experiment-side degradation model override
- scripts/run_full_cycle_aging_experiment_50cycles.py::_reconfigure_with_degradation
- scripts/run_visible_aging_experiment_50cycles.py::_reconfigure_with_degradation
- Replaces model with options-enabled DFN in script layer.

Path C: lifecycle reinitialize
- pybamm_cell_model.py::reinitialize_from_final_solution
- Rebuilds DFN from final solution but currently uses default DFN constructor (without replaying degradation options).

Boundary trigger path:
- simulation_engine.py calls reinitialize_from_final_solution at cycle boundaries.

Observed consequence (validated):
- S0->S2 option/submodel mismatch.
- SEI and LAM options downgraded after reinitialize.

## 3) New Canonical Configuration Object Design

Owner: PyBaMMCellModel (single owner)

Proposed immutable payload (example fields):
- model_family: "lithium_ion.DFN"
- model_options: dict
- parameter_set: str
- parameter_overrides: dict
- current_input_name: str
- initial_soc_fraction: float
- build_metadata:
  - pybamm_version
  - config_version
  - created_by

Design rules:
1. Exactly one source-of-truth object inside PyBaMMCellModel.
2. All model (re)construction must consume this object via one builder function.
3. Reinitialize must never construct DFN without canonical options payload.
4. Configuration object is read-only after freeze (or copied defensively before use).

Serialization compatibility:
- Internal only for runtime consistency; no report schema impact.

## 4) Required Constructor Signature Changes

Current constructor (conceptual):
- capacity_ah
- initial_soc_pct
- resistance_offset_ohm
- parameter_set
- parameter_overrides

Planned constructor additions (backward-compatible defaults):
- model_options: dict | None = None
- model_config: dict | None = None  (optional explicit canonical payload input)

Planned precedence:
1. If model_config provided, use it as canonical source.
2. Else compose canonical source from parameter_set/parameter_overrides/model_options/current input name.
3. Default model_options should preserve current behavior when not provided.

Backward compatibility:
- Existing call sites without options continue to work.
- Experiment scripts pass model_options through constructor/API rather than external model replacement.

## 5) Reinitialize Flow Before/After Diagrams

### Before

Experiment Script
-> builds options-enabled DFN (script helper)
-> Simulation runs event loop
-> cycle boundary reached
-> simulation_engine calls reinitialize_from_final_solution
-> PyBaMMCellModel rebuilds default DFN (options omitted)
-> options/submodels diverge (S0 != S2)

### After (Option B)

Experiment Script
-> declares options intent (constructor/API only)
-> PyBaMMCellModel stores canonical config object
-> Simulation runs event loop
-> cycle boundary reached
-> simulation_engine calls reinitialize_from_final_solution
-> PyBaMMCellModel rebuilds DFN via canonical builder using same config
-> apply set_initial_conditions_from(final_solution)
-> options/submodels preserved (target: S0 == S2 for config/submodel identity)

Lifecycle invariants to preserve:
- Keep boundary reinitialize pattern.
- Keep state carry-over semantics through set_initial_conditions_from.
- Keep event loop behavior unchanged.

## 6) Risk Analysis

R1. Hidden alternate DFN build paths remain
- Impact: partial fixes; drift persists.
- Mitigation: enforce single internal builder and deprecate script-side direct reconfigure helper usage.

R2. Backward-compatibility break in constructor usage
- Impact: external scripts/tests fail.
- Mitigation: additive optional args only; preserve old defaults.

R3. Inadvertent change to throughput continuity
- Impact: regression in carry-over behavior.
- Mitigation: preserve set_initial_conditions_from path unchanged; validate throughput monotonicity in Phase 1/2/3.

R4. Diagnostics extraction regressions
- Impact: missing LLI/LAM/SEI/resistance fields.
- Mitigation: keep variable names and extraction layer untouched; add non-schema checks only.

R5. Report pipeline regressions
- Impact: JSON/MD reporting breaks.
- Mitigation: no artifact schema changes; run existing report generation validations.

R6. Solver behavior drift
- Impact: numerical differences due to unintended build-time changes.
- Mitigation: no solver or policy setting modifications; isolate to config replay parity.

## 7) Validation Impact Analysis

Expected positive impact:
- Eliminate S0->S2 degradation option downgrades observed in validation artifacts.
- Eliminate S0->S2 degradation submodel downgrades:
  - SEIGrowth -> NoSEI
  - LossActiveMaterial -> Constant

Expected neutral impact (must remain unchanged):
- Throughput carry-over continuity.
- Cycle boundary workflow (event sequencing and reinitialize call timing).
- Diagnostics extraction API and variable names.
- Experiment report schema/columns/sections.
- Solver configuration and charge/discharge control policy.

Acceptance checkpoints:
1. Phase 1 (2-cycle S0/S1/S2/S3):
- S0 vs S2 options identical for degradation-relevant keys.
- S0 vs S2 degradation submodel identities unchanged.

2. Phase 2 (10-cycle sanity):
- LLI/LAM/SEI/resistance traces available and continuity-preserving.
- throughput monotonic behavior preserved.

3. Phase 3 (50-cycle accelerated):
- No option/submodel collapse signature at cycle-1->2 boundary.
- artifact/report compatibility preserved.

## 8) Rollback Strategy

Rollback trigger conditions:
- Throughput discontinuity or carry-over regressions.
- report schema breakages.
- diagnostics availability regressions.
- unexpected solver/policy behavior drift.

Rollback plan:
1. Revert only Option B-related commits in PyBaMMCellModel and experiment call-site wiring.
2. Keep validation artifacts for postmortem comparison.
3. Restore prior branch baseline behavior.
4. Re-run pre-change 2-cycle validation to confirm baseline restored.

Operational guidance:
- Land changes behind a temporary feature flag or branch-gated integration path if possible.
- Roll forward only after Phase 1 pass; do not proceed to long-cycle runs otherwise.

## Design-to-Code Mapping Summary

Primary mapping:
- pybamm_cell_model.py
  - Add canonical config object
  - Add single builder function
  - Route _initialize_dfn and reinitialize_from_final_solution through same builder

Call-site mapping (intent-only scripts):
- scripts/run_full_cycle_aging_experiment_50cycles.py
- scripts/run_visible_aging_experiment_50cycles.py
  - migration away from script-owned configuration
  - scripts provide intent only; model owner performs construction, reconstruction, and configuration replay

## Approval Gate Note

Architecture review approved.

Execution constraints for implementation phase:
1. Proceed behind a dedicated feature branch.
2. Phase 1 (S0/S1/S2/S3) validation is a mandatory gate before any 10-cycle or 50-cycle rerun.

No-change guarantees:
- simulation_engine cycle workflow semantics unchanged
- report artifact schema unchanged
- diagnostics key set unchanged
- solver/policy/parameter/coefficient unchanged
