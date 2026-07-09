# aging_divergence_research_plan_20260709

## Objective
Establish a design-only, gate-based research plan to test whether intentional cell mismatch in parallel cells produces:
- current imbalance
- stress divergence
- degradation divergence
- capacity divergence
- feedback between current-sharing and aging

This plan must preserve the validated Option B baseline and avoid algorithmic changes before gated validation.

## Background and Current Validated Baseline
- Option B degradation-configuration continuity fix is validated.
- Root cause addressed: degradation options were not preserved across cycle-boundary reinitialization.
- Option B introduced canonical model-configuration ownership in `PyBaMMCellModel` and passed Phase 1/2/3 gates.
- Current-sharing owner remains `get_resistance()` (SOC-based + resistance offset).
- `get_effective_resistance()` audit indicates primary dependence on operating point (SOC/voltage/current), with no robust aging-awareness evidence yet.

## Why This Is a New Branch
- Research introduces intentional mismatch experiments and new divergence metrics.
- To protect validated continuity baseline and release path, all exploratory work is isolated on:
  - `feature/aging-divergence-research`
- No direct baseline replacement or merge into `main` is permitted without explicit instruction.

## Experiment A/B/C Definitions

### Experiment A: Capacity Mismatch Only
- Cell A: baseline nominal capacity.
- Cell B: reduced nominal capacity (target levels: 90%, 80%).
- No additional resistance-offset mismatch.
- Purpose:
  - quantify SOC divergence and throughput divergence under pure capacity asymmetry
  - observe aging divergence emergence without explicit resistance asymmetry

### Experiment B: External Resistance Mismatch Only
- Same nominal capacities for A/B.
- Apply resistance offset mismatch to one cell.
- Purpose:
  - isolate current-imbalance response from resistance asymmetry
  - quantify stress divergence without capacity asymmetry confound

### Experiment C: Combined Mismatch
- Capacity mismatch + resistance-offset mismatch.
- Purpose:
  - stress-test coupled divergence and possible positive feedback loops
  - identify nonlinear amplification behavior vs A/B single-factor cases

## Required Metrics
For each full cycle and each cell, capture:
- Current waveform-derived metrics:
  - average current
  - peak current
  - effective C-rate
- Throughput capacity
- SOC:
  - start/end
- Voltage:
  - start/end/min/max
- Aging diagnostics:
  - LLI
  - SEI capacity loss
  - LAM_ne
  - LAM_pe
- Resistance diagnostics:
  - `get_resistance()`
  - `get_effective_resistance()` (if available)

Derived divergence metrics:
- current imbalance ratio
- throughput imbalance ratio
- degradation divergence (A vs B) for LLI/SEI/LAM
- capacity divergence (if available from validated physical-capacity definition; otherwise mark as not-available)

Reporting constraints:
- Do not present nominal-derived FCC/SOH as physical SOH.
- Keep metric-validity language.
- If FCC/SOH is displayed, label as nominal-derived placeholder unless validated physical capacity exists.

## Success Criteria
- Metrics pipeline captures all required per-cycle/per-cell fields for mismatch scenarios.
- Divergence metrics are numerically stable across short smoke runs.
- A/B/C factor effects are distinguishable in direction and magnitude.
- No regression to Option B continuity behavior.

## Failure Criteria
- Missing required metrics (especially per-cell aging and current imbalance ratios).
- Inconsistent indexing/alignment between cycle-level and per-cell diagnostics.
- Any continuity regression across cycle boundaries.
- Any accidental shift of current-sharing owner logic before gate approval.

## Risks
- Confounding between SOC-window effects and degradation effects.
- Over-interpretation of short-run trends as long-term aging behavior.
- Non-comparable runs due to uncontrolled initial-state or config drift.
- Metric inflation due to near-zero denominators in imbalance ratios.

## What Not To Change
- Do not change current-sharing owner (`get_resistance()`) yet.
- Do not introduce an aging-aware resistance formula yet.
- Do not tune degradation coefficients yet.
- Do not modify solver settings.
- Do not alter validated Option B baseline behavior directly.
- Do not run long experiments before decision gates.

## Proposed Implementation Sequence
1. Gate 1: Plan approval
- Review and approve this research plan and metric contract.

2. Gate 2: 2-cycle or 3-cycle smoke instrumentation check
- Verify full required metric capture and alignment for A/B/C templates.
- Validate metric-validity labels and placeholder warnings.

3. Gate 3: 10-cycle mismatch smoke
- Run A/B/C smoke experiments with fixed seeds/configs.
- Confirm divergence signals are reproducible and interpretable.

4. Gate 4: long-run divergence experiment (50 or 100 cycles)
- Run only after Gate 3 pass.
- Produce comparative divergence report across A/B/C.

## Decision Gates (Formal)
- Gate 1: Research plan reviewed and approved.
- Gate 2: 2-cycle/3-cycle smoke confirms metrics captured correctly.
- Gate 3: 10-cycle mismatch smoke passes.
- Gate 4: Then, and only then, 50-cycle or 100-cycle divergence run.
