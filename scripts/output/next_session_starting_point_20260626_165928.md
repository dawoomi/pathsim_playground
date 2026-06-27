# Next Session Starting Point

Scope: handoff note only. No production code changes in this session.

## 1) What is complete

- Multi-cycle freeze root cause was previously identified and B2 lifecycle transition was adopted.
- Charging diagnostics were completed for:
  - early CV entry issue
  - 30s CV-duration termination issue
  - CV-phase oscillation behavior
- Governing design documents were created:
  - [scripts/output/cccv_state_machine_contract_20260626_160312.md](scripts/output/cccv_state_machine_contract_20260626_160312.md)
  - [scripts/output/cccv_ownership_review_20260626_162352.md](scripts/output/cccv_ownership_review_20260626_162352.md)
  - [scripts/output/cccv_charge_cycle_traceability_20260626_165819.md](scripts/output/cccv_charge_cycle_traceability_20260626_165819.md)
- Ownership and decision traceability were explicitly agreed:
  - cell models expose state only
  - Simulator interprets state and owns charge-cycle decisions
  - only `simulation_engine.py` may select the winning charge-cycle outcome

## 2) Accepted architecture

- Ownership Contract is authoritative.
- Simulator owns:
  - phase transitions
  - termination arbitration
  - safety decisions
- PyBaMM owns:
  - electrochemical evolution
  - voltage/current response
  - degradation state evolution
- No module may own both:
  - electrochemical behavior definition
  - termination authority

## 3) What Option B means

Option B is the approved implementation baseline.

Meaning:
- Keep the current ParallelPack-style architecture.
- Keep Simulator as the owner of CC/CV phase logic, termination arbitration, and safety.
- Keep PyBaMM as the owner of cell-level electrochemical behavior and response.
- Align charging behavior to PyBaMM CCCV semantics without delegating the full pack workflow to a pure PyBaMM Experiment architecture.
- Option C remains the long-term target; Option A is fallback only.

## 4) What Slice 1 means

Slice 1 is the smallest implementation slice allowed before any controller redesign.

Meaning:
- No controller tuning yet.
- No new magic thresholds.
- No change of chemistry parameters.
- No shift of termination authority into cell models.
- Only restructure `simulation_engine.py` so charge-cycle decisions are explicitly separated into:
  - phase transition
  - command generation
  - termination candidate evaluation
  - winning termination selection
- Behavior should remain unchanged in Slice 1.

## 5) What is explicitly NOT solved yet

- Stable CV-hold behavior is not solved.
- Taper-current normal termination is not yet achieved in the current patched runtime behavior.
- The current CV path still shows bang-bang / oscillatory behavior in diagnostics.
- Safety termination is still reached in the observed charge case instead of normal `cv_taper_current` termination.
- No approved production implementation of Option B has been applied yet.

## Next action for future session

- Start with Slice 1 only.
- Apply Gate 1: Ownership Contract.
- Apply Gate 2: CCCV State-Machine Contract.
- Then perform Gate 3: smallest code implementation in `simulation_engine.py` only if Gates 1 and 2 are satisfied.
