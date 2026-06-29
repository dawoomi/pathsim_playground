# CCCV Ownership Compliance Review

Scope: architecture review only. No production code changes.
Baseline contract: [scripts/output/cccv_state_machine_contract_20260626_160312.md](scripts/output/cccv_state_machine_contract_20260626_160312.md)

## 1) Current Responsibility Mapping

### A. simulation_engine.py

Observed responsibilities:
- Phase transitions (CC->CV): yes.
- Termination arbitration (taper/safety/SOC/time): yes.
- Safety decisions (max-cell voltage): yes.
- CV control law generation (pack current command from voltage error): yes.
- Cycle-level orchestration and stop reason bookkeeping: yes.

Ownership alignment:
- Aligned with Simulator ownership:
  - phase transitions
  - termination arbitration
  - safety decisions
  - orchestration/bookkeeping
- Potentially mixed ownership (see below):
  - CV control law tries to approximate voltage-hold behavior externally while PyBaMM is expected to own electrochemical response.

### B. parallel_pack_block.py

Observed responsibilities:
- Pack current split into per-cell currents via resistance model.
- Optional sharing source selection (placeholder resistance vs DFN effective resistance).
- Calls per-cell update(current, dt).
- Outputs pack-coupling telemetry (currents/SOCs).

Ownership alignment:
- Aligned with Simulator ownership:
  - parallel current sharing
  - pack-level coupling/balancing logic
  - external resistance-driven distribution
- Does not intrude into termination arbitration/safety policy directly.

### C. pybamm_cell_model.py

Observed responsibilities:
- Per-cell DFN setup and stepping.
- Voltage/SOC extraction from PyBaMM solution.
- Optional effective resistance probing via short perturbed DFN steps.
- B2 lifecycle reinitialization between cycles.
- Internal degradation state evolution is implicit through DFN states.

Ownership alignment:
- Aligned with PyBaMM ownership:
  - electrochemical state evolution
  - voltage/current response
  - degradation state evolution
- Wrapper-level utilities (SOC extraction, lifecycle bridge) are integration glue and acceptable if they do not override physics.

## 2) Contract Violations

### Confirmed violations: none (hard violation)

No module directly violates explicit top-level ownership lines in a strict sense:
- Simulator still owns transitions/arbitration/safety.
- PyBaMM still owns per-cell electrochemical evolution.

### Practical contract tension (soft violation risk)

- In simulation_engine.py, the external CV command law can dominate trajectory shape at a control level that semantically overlaps with "CV hold behavior" expected from protocol semantics.
- This is not a formal ownership breach, but it conflicts with the contract intent that PyBaMM should provide protocol-consistent response while Simulator handles phase/arbiter concerns.

## 3) Ambiguous Ownership Areas

### Ambiguity A: "Who owns CV hold behavior?"
- Current state: Simulator computes CV current command explicitly each step.
- Contract intent: Simulator owns phase and arbitration; PyBaMM owns response dynamics.
- Ambiguity: whether voltage-hold control law itself is considered orchestration (Simulator) or protocol physics behavior (PyBaMM side semantics).

### Ambiguity B: Effective resistance estimation location
- pybamm_cell_model.py computes DFN-derived effective resistance snapshots used by parallel_pack_block.py.
- This is cross-boundary glue: PyBaMM-derived quantity used for Simulator coupling decisions.
- Not wrong, but ownership of calibration/stability policy for this resistance is not explicitly specified in contract.

### Ambiguity C: SOC in control/termination
- SOC derives from PyBaMM discharge-capacity variable inside wrapper.
- Simulator may use SOC bounds as additional termination criteria.
- Boundary is mostly clear, but "SOC semantics for control vs reporting" should be explicitly frozen.

### Ambiguity D: Lifecycle (B2) reinitialization ownership
- Reinitialize-from-final-solution is cell-wrapper logic, triggered by Simulator at cycle boundary.
- This is integration-level responsibility split across modules; contract currently does not explicitly name lifecycle owner.

## 4) Required Refactoring Boundaries (Architecture-Level, No Code Proposal)

To preserve ownership contract during future implementation, boundary rules should be explicit:

1. Simulator boundary
- Owns only:
  - state transitions (CC/CV)
  - termination arbitration (normal vs safety)
  - safety event decisions
  - pack-level coupling/current sharing
  - telemetry and bookkeeping
- Must not encode physics-substituting logic that effectively redefines electrochemical CV behavior beyond orchestration intent.

2. PyBaMM/cell boundary
- Owns only:
  - per-cell electrochemical and degradation evolution
  - physically consistent voltage/current response to applied current protocol
- Wrapper may expose measurements and derived observables, but should not absorb pack policy decisions.

3. Integration boundary
- Cross-cutting elements requiring explicit contract ownership tag:
  - effective resistance derivation and caching policy
  - SOC observable definition used by termination/reporting
  - cycle-boundary lifecycle reinitialization semantics

## 5) Implementation Risks (if ownership boundaries remain implicit)

### Risk 1: Control-law/physics overlap
- External CV control logic may continue to act as a surrogate physics controller, blurring ownership and producing non-protocol CCCV behavior.

### Risk 2: Boundary drift across modules
- Simulator and cell wrapper may both evolve control-related logic, making failures hard to localize (orchestration bug vs physics response bug).

### Risk 3: Validation ambiguity
- If ownership is not explicit, a failed CCCV acceptance test may have multiple plausible roots without clear accountable layer.

### Risk 4: Coupling instability under pack sharing
- Effective-resistance-driven sharing plus external CV commanding can introduce oscillatory interactions unless ownership and update cadence are clearly defined.

### Risk 5: Lifecycle side effects
- Cycle reinitialization behavior can be mistaken for control behavior if lifecycle ownership and guarantees are undocumented.

---

## Review Conclusion

- Hard ownership violations are not currently evident.
- The main issue is architectural ambiguity at the CV hold layer (Simulator control law vs PyBaMM protocol-consistent behavior).
- Before implementation changes, the project should lock boundary definitions for:
  - CV hold authority,
  - effective resistance governance,
  - lifecycle ownership,
  - SOC semantic role in arbitration.
