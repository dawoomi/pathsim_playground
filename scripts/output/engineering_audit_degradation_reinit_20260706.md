# Engineering Audit Report: Degradation Mechanism Continuity Across Cycle Reinitialization

Date: 2026-07-06
Scope: Determine whether degradation mechanisms are lost during cycle-boundary reinitialization.
Constraints honored: No code changes, no solver changes, no parameter changes, no degradation coefficient changes.

## 1. Executive Summary

### Problem statement
Observed behavior: in accelerated aging runs, LLI/LAM/SEI metrics show either extremely small movement or a first-cycle movement followed by near-flat values, which is inconsistent with expected cumulative degradation under repeated cycling.

Key audit question: are degradation mechanisms being dropped when the model is rebuilt at cycle boundaries?

### Current evidence
- Degradation options are explicitly configured at experiment start in 50-cycle scripts.
- Cycle boundary lifecycle calls a reinitialization routine every event boundary.
- Reinitialization routine rebuilds DFN with default constructor, without explicitly reapplying degradation options.
- 50-cycle traces show strong cycle-1 transition for LLI/LAM/SEI followed by near-zero cycle-to-cycle deltas from cycle 2 onward.

### Confidence level
High confidence that H2 (degradation option loss on reinit) is the primary cause.
Estimated confidence: 0.88.

Rationale: architecture trace and data pattern are mutually consistent and specific to a boundary-transition discontinuity.

## 2. Experimental Evidence

### 10-cycle results
Source:
- scripts/output/pybamm_aging_validation_10cycles_20260706_134759/report.json
- scripts/output/aging_cycle_summary_20260706_134759/full_cycle_degradation.csv

Observed:
- full cycles completed: 10
- LLI: 0.0033147622773981 -> 0.00331476210836 (delta -1.6903809992377394e-10)
- LAM_ne: 2.8421709430404014e-14 -> 2.8421709430404014e-14 (delta 0.0)
- LAM_pe: 0.0 -> 0.0 (delta 0.0)
- SEI capacity loss: 0.0 -> 0.0 (delta 0.0)
- Resistance: 6.25302116427335 -> 6.176239363589645 (delta -0.07678180068370466)
- Throughput capacity: 4.59816677933644 -> 43.36208484124085 (monotonic increase)

Interpretation:
- Cycling throughput accumulates normally.
- LLI/LAM/SEI remain effectively flat over 10 full cycles.

### 50-cycle results
Sources:
- scripts/output/full_cycle_aging_experiment_20260701_160255_50cycles/degradation_by_cycle.csv
- scripts/output/full_cycle_aging_experiment_20260701_160255_50cycles/trace_with_degradation.csv
- scripts/output/visible_aging_experiment_20260701_131345_50cycles/degradation_by_cycle.csv
- scripts/output/visible_aging_experiment_20260701_131345_50cycles/trace_with_degradation.csv

Observed pattern in both 50-cycle protocols:
- Pronounced shift between cycle 1 and cycle 2 for LLI/LAM/SEI-related quantities.
- From cycle 2 to cycle 50, values are effectively flat (near machine precision changes for LLI; exactly flat for several LAM/SEI metrics).

### LLI observations
- Full protocol (0-100% + voltage/CV limits), Cell A trace end-of-cycle:
  - c1: 0.0042599838683514
  - c2: 0.0042554751676391
  - c50: 0.0042554745173646
  - c2->c50 delta: -6.502745000455668e-10
- Visible protocol (10-90% SOC), Cell A trace end-of-cycle:
  - c1: 0.0033408195712922
  - c2: 0.0033018640307034
  - c50: 0.0033018635814272
  - c2->c50 delta: -4.4927620001036783e-10

Assessment: first-cycle discontinuity then near-flat trajectory.

### LAM observations
- LAM_ne, Cell A trace end-of-cycle:
  - Full protocol: c1 1.804902456825e-04 -> c2 2.8421709430404014e-14 -> c50 2.8421709430404014e-14
  - Visible protocol: c1 1.412038549659e-04 -> c2 2.8421709430404014e-14 -> c50 2.8421709430404014e-14
- LAM_pe remains approximately zero throughout after cycle boundary.

Assessment: immediate collapse to numerical floor by cycle 2, then constant.

### SEI observations
- Visible protocol (sei_loss_a_ah available in trace):
  - c1: 0.0002483571402992
  - c2: 0.0
  - c50: 0.0
  - c2->c50 delta: 0.0

Assessment: non-zero at cycle 1 end, reset to zero by cycle 2, then flat.

### Resistance observations
- 10-cycle validation: non-flat resistance trace with moderate drift/noise while throughput rises.
- 50-cycle full protocol: resistance nonzero and evolving (Cell A ~2.56 -> ~4.17 ohm; Cell B ~2.69 -> ~14.40 ohm).
- 50-cycle visible protocol: large resistance levels after cycle 2 (~878 ohm scale) with modest later variation.

Assessment: resistance does not show the same strict flatline as LLI/LAM/SEI; it is not sufficient alone to conclude degradation submodels are continuously active.

## 3. Architecture Trace

### Initial model creation path
- Base DFN initialization in cell wrapper:
  - pybamm_cell_model.py lines 67-80
- Constructor used:
  - pybamm.lithium_ion.DFN() (default options)

### Degradation option configuration path
- Experiment scripts build DFN with degradation options through reconfigure helper and set overrides:
  - scripts/run_full_cycle_aging_experiment_50cycles.py lines 167-193
  - scripts/run_visible_aging_experiment_50cycles.py lines 154-181

### Cycle boundary lifecycle flow
- Cycle engine performs lifecycle transition on each boundary:
  - simulation_engine.py lines 1623-1631
- Invocation:
  - cell_model.reinitialize_from_final_solution()

### Reinitialization flow
- Reinit rebuilds model from final solution but reconstructs DFN with default constructor:
  - pybamm_cell_model.py lines 341-353
- Reinit applies parameter overrides but no degradation option object is passed into DFN constructor.

Architecture implication:
- Any degradation options that existed only in the initial experiment-side model construction are not guaranteed to persist after boundary reinit.

## 4. Hypothesis Evaluation

### H1: Degradation mechanisms active but too weak
Evidence For:
- Chen2020 baseline degradation parameters are generally weak over short horizons.
- 10-cycle run shows tiny LLI movement and near-zero LAM/SEI.

Evidence Against:
- Accelerated overrides are explicitly set in 50-cycle experiments.
- Strong cycle-1 movement followed by cycle-2+ flatline is not a typical signature of simply weak but continuously active mechanisms.

Confidence level:
- Medium-low as primary explanation (0.40).
- Plausible secondary factor.

### H2: Reinitialization rebuilds DFN without degradation options
Evidence For:
- Lifecycle transition calls reinitialize on every cycle boundary.
- Reinitialize path uses DFN default constructor with no explicit degradation options.
- Data pattern: cycle-1 nonzero degradation pulse then cycle-2+ flatline in LLI/LAM/SEI across 50-cycle runs.

Evidence Against:
- No direct runtime print/log of model.options before and after reinit in current artifacts.
- Some degradation variables may still exist in default model namespace, so variable presence alone is not proof of identical option coupling.

Confidence level:
- High (0.88).
- Most consistent with architecture and observed discontinuity pattern.

### H3: Parameter set produces negligible degradation
Evidence For:
- Chen2020 defaults include very small SEI rate and zero LAM factors prior to overrides.
- If effective model after reinit reverts to default-like behavior, negligible long-run movement is expected.

Evidence Against:
- Experiment start applies accelerated overrides that should increase visibility if options remain continuously coupled.
- First-cycle movement indicates at least transient active degradation contribution.

Confidence level:
- Medium as contributory context (0.63), low as sole explanation.

### H4: Selected observables do not represent actual degradation
Evidence For:
- Current monitoring emphasizes boundary scalar summaries (LLI/LAM/SEI capacity loss, resistance).
- Additional degradation observables exist and may better capture mechanism activity (for example side-reaction totals, SEI current density/thickness trajectories).

Evidence Against:
- Tracked observables include canonical degradation quantities (LLI/LAM/SEI capacity loss) and should not all collapse to floor after cycle 1 if mechanisms remain fully coupled and active.
- The cycle-1 discontinuity itself is informative and aligns with architecture break hypothesis.

Confidence level:
- Medium-low as primary cause (0.45), plausible as measurement-completeness risk.

## 5. Proof Requirements

To prove or disprove H2 with high certainty, collect the following exact runtime evidence on the same run:

1. model.options snapshot before cycle 1 starts (for each cell)
- Record full model.options dictionary or normalized subset:
  - SEI option
  - loss of active material option
  - any related cracking/plating options if present

2. model.options snapshot immediately after first reinitialize_from_final_solution call
- Same normalized subset and full dictionary hash/serialized diff.

3. Degradation variable and submodel continuity before/after reinit
- Variable availability and representative values for:
  - Loss of lithium inventory [%]
  - LAM_ne [%]
  - LAM_pe [%]
  - Loss of capacity to negative SEI [A.h]
- Submodel key presence or type for SEI and active-material-loss related submodels.

4. One-boundary differential trace
- Compare cycle-1-end to cycle-2-start for above variables with identical extraction method.
- Confirm whether discontinuity corresponds exactly to reinit boundary.

Acceptance criteria to confirm H2:
- Options differ pre/post reinit in a way that removes or alters degradation coupling, and
- degradation variable behavior shows boundary discontinuity consistent with that option change.

Acceptance criteria to reject H2:
- Options and relevant submodel configuration are identical pre/post reinit, and
- no boundary-specific degradation discontinuity attributable to model rebuild is observed.

## 6. Recommended Next Step

NO implementation proposed here.

Smallest validation experiment required to prove or reject H2:

- Single short run: 2 full cycles only, same accelerated option set currently used.
- Capture exactly four snapshots per cell:
  - S0: pre-cycle-1 model.options and selected degradation variable availability
  - S1: cycle-1 end (pre-reinit)
  - S2: immediately post-reinit (before cycle-2 stepping)
  - S3: cycle-2 end
- Decision rule:
  - If S0 and S2 options differ for degradation settings and S1->S2 shows degradation reset/discontinuity, H2 confirmed.
  - If S0 and S2 options match and S1->S2 continuity is preserved, H2 not confirmed; investigate H1/H3/H4 next.

This 2-cycle boundary-focused experiment is the minimal, highest-signal test to resolve H2 without changing solver, coefficients, or cycle protocol families.
