# Engineering Decision Record: Charger Fidelity Scope for Battery Simulator

- EDR ID: EDR-0001
- Date: 2026-06-30
- Status: Accepted for current simulator phase
- Owners: Battery Simulator team

## Decision Question
How much charger fidelity is required for current Battery Simulator goals?

## Original Goals in Scope
- Aging studies
- Current sharing
- SOC divergence
- FCC/SOH tracking
- Step Charge research
- Future Anode Potential research

## Decision Summary
1. Minimum charger fidelity required now:
   - Keep a policy-driven CC/CV command generator with safety-aware stage orchestration.
   - Preserve physically plausible command constraints (ramp limiting, pack/per-cell limits, termination arbitration).
   - Ensure deterministic transition handling (CC to CV latch, timeout/taper checks, repeatable state progression).
   - Ensure traceability of command, measured response, and termination reason for analysis workflows.

2. Charger capabilities intentionally out of scope for current phase:
   - Full production charger firmware behavior equivalence.
   - Multi-loop embedded control stack emulation (inner current loop + full supervisory loop timing details).
   - Hardware-level PWM/switching dynamics and converter non-idealities.
   - Vendor-specific calibration tables and diagnostic fault catalogs.
   - Communication bus and charger ECU protocol behavior beyond current simulator needs.

3. PI-style CV policy timing decision:
   - PI-style CV policy is not a hard requirement to satisfy most current research goals.
   - PI-style CV policy is a planned enhancement for control-fidelity closure, especially where CV end behavior materially affects conclusions.
   - Adopt PI-style CV now only for studies where CV tail dynamics and taper realism are first-order study variables.

## Minimum Fidelity Definition (Required Baseline)
The simulator is considered fit-for-purpose for current goals when all of the following are true:
- CC/CV stage behavior is stable and reproducible across runs.
- Current sharing and SOC divergence trends are governed by cell/pack physics, not charger artifacts.
- FCC/SOH trend studies can be run with consistent charge-cycle boundary conditions.
- Step Charge experiments can inject and compare command profiles with interpretable outcomes.
- Safety termination behavior is explicit, logged, and explainable.

## Goal-by-Goal Fidelity Assessment

### Aging Studies
- Required now: moderate charger fidelity with consistent cycle boundaries and realistic current limits.
- Not required now: full production controller emulation.

### Current Sharing
- Required now: reliable per-cell/parallel-branch current constraints and pack-level command consistency.
- Not required now: detailed charger hardware dynamics.

### SOC Divergence
- Required now: stable, repeatable charging trajectory and accurate state propagation.
- Not required now: high-fidelity controller internal state model.

### FCC/SOH Tracking
- Required now: repeatable CC/CV process and termination logic traceability.
- Not required now: embedded-grade controller micro-behavior.

### Step Charge Research
- Required now: policy interface flexibility and robust command/ramp handling.
- Not required now: vendor-specific charger control details.

### Future Anode Potential Research
- Required now: none beyond current baseline for preparatory work.
- Likely required later: tighter CV regulation realism and reduced control-induced artifacts, potentially including PI-stateful policy.

## PI-Style CV Policy Position
- Current phase position: Future enhancement, not mandatory baseline.
- Promote to required when any of the following triggers are met:
  - CV-tail behavior drives the primary research metric.
  - Regeneration/oscillation artifacts are large enough to bias study conclusions.
  - Taper termination realism is required for publication or validation targets.
  - Anode-potential-focused studies require tighter end-of-charge control realism.

## Consequences
- Positive:
  - Preserves development velocity and research throughput.
  - Keeps architecture modular via policy interface and stage ownership boundaries.
  - Avoids premature complexity before clear study-driven need.

- Trade-offs:
  - Late-CV control realism remains limited under memoryless policies.
  - Some CV-tail metrics may require caution tags in analysis reports.

## Guardrails for Current Reporting
Until PI-style CV is promoted to required, reports should:
- Label charger-control fidelity level explicitly.
- Mark CV-tail-sensitive conclusions as conditional on current policy class.
- Include termination reason and late-CV behavior diagnostics in result artifacts.

## Revisit Criteria
Re-open this EDR when:
- A study objective explicitly depends on high-fidelity CV tail behavior.
- Control artifacts become a dominant uncertainty term in results.
- Team commits to anode potential analysis requiring stronger charger realism.
