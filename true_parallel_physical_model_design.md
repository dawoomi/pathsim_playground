# True Parallel Physical Coupling Model Design Review

## Executive Summary

This document defines requirements for a next-generation physical parallel-cell coupling model using only evidence from Gate 3 through Gate 7 and current implementation review.

What is now validated:

- The current approximation block is algebraically consistent for its own equations in reported runs (near-zero KCL and bus residuals).
- The current diagnostic harness can expose observability differences under selected conditions (for example, Rc asymmetry in Gate 3 and Gate 4).
- Under symmetric Rc, direct SOC mismatch can produce observable rest equalization signals in Gate 5 outputs.

What is not validated:

- Physical realism of equalization magnitude and trajectory is not validated by residual checks alone.
- Capacity-mismatch-only equalization is not consistently supported under symmetric Rc across Gates 4, 6, and 7.
- Clean physical variable semantics (OCV, internal voltage, terminal voltage, bus voltage) are not fully separated in current instrumentation.

What evidence came from Gates 3 to 7:

- Gate 3: symmetric Rc observability-limited; asymmetric Rc gives observable rest current; residuals pass.
- Gate 4: symmetric Rc capacity sweep shows zero rest equalization metrics, while asymmetric Rc shows nonzero observability.
- Gate 5: symmetric Rc with SOC divergence shows nonzero rest equalization signals.
- Gate 6: capacity mismatch at equal initial SOC shows nonzero OCV proxy gap but Va-Vb at first-rest entry remains 0.
- Gate 7: high-SOC vs low-SOC comparison under symmetric Rc shows no clear operating-point separation in first-rest equalization for mismatch cases (all zero in this matrix).

Reviewer-safe conclusion:

- Evidence supports continued use of current block as a diagnostic approximation.
- Evidence does not support claiming physical validation of capacity-driven equalization under present variable definitions.

## Current Approximation Review

Current model (diagnostic approximation):

- Ibal = (Va - Vb) / (RcA + RcB)
- Ia and Ib are solved algebraically from Va, Vb, Ipack, RcA, RcB in the current block implementation.

Purpose:

- Diagnostic approximation.
- Research prototype for observability mapping.

Strengths:

- Algebraic consistency.
- Stable residual behavior in Gates 3 to 7 outputs.
- Fast to run and suitable for broad short-case sweeps.

Limitations:

- Capacity-induced OCV mismatch does not reliably produce rest equalization under symmetric Rc in current evidence.
- Variable semantics remain partially ambiguous across solve-time values, rest-boundary snapshots, and OCV proxies.
- Residual pass validates equation consistency, not physical correctness.

## Evidence Review

### Gate 3

Validated Fact:

- Symmetric Rc case showed no observable rest equalization while residual checks passed.
- Small asymmetric Rc case showed observable rest equalization while residual checks passed.

Plausible Hypothesis:

- Asymmetry acts as an observability lever in the current approximation.

Not Validated:

- Physical realism of observed equalization behavior under mild mismatch alone.

### Gate 4

Validated Fact:

- Symmetric Rc capacity sweep rows reported zero rest equalization metrics.
- Asymmetric Rc rows reported nonzero rest equalization metrics.

Plausible Hypothesis:

- Current approximation is highly sensitive to Rc asymmetry for observability.

Not Validated:

- That asymmetric observability behavior directly maps to true physical pack behavior.

### Gate 5

Validated Fact:

- Under symmetric Rc with direct SOC mismatch, nonzero rest equalization metrics were observed in multiple cases.

Plausible Hypothesis:

- In this approximation, SOC-driven voltage divergence can trigger equalization signals.

Not Validated:

- Monotonic and physically realistic equalization trend across all mismatch levels.

### Gate 6

Validated Fact:

- Capacity mismatch cases showed nonzero OCV proxy differences at first-rest boundary.
- The same rows showed Va-Vb equal to 0 at that boundary.

Plausible Hypothesis:

- OCV proxy and modeled terminal-voltage signal are not equivalent in current instrumentation.

Not Validated:

- Capacity-mismatch-only equalization as a physical claim under current formulation.

### Gate 7

Validated Fact:

- Symmetric Rc high-SOC vs low-SOC matrix completed with near-zero residuals.
- For mismatch cases, first-rest equalization metrics were zero in both regions in this matrix.

Plausible Hypothesis:

- No clear operating-point dependence signal was observed under current approximation and selected measurement point.

Not Validated:

- That low-SOC elevated impedance is the primary cause of weak/inconsistent equalization behavior in current outputs.

## Variable Ownership Proposal

The next-generation model should use explicit variable ownership and meaning.

| Variable | Definition | Category | Source Type |
|---|---|---|---|
| OCV_A, OCV_B | Open-circuit voltage for each cell state | Cell state variable | PyBaMM outputs or validated OCV extraction path |
| CellInternalVoltage_A, CellInternalVoltage_B | Cell electrochemical internal driving voltage before branch path drop | Cell coupled state | PyBaMM-derived quantity (if exposed) or model state abstraction |
| BusVoltage | Shared node voltage of the parallel bus | Algebraic state | Solver unknown |
| BranchCurrent_A, BranchCurrent_B | Branch currents through each cell path | Algebraic state | Solver unknown |
| PackCurrent | External pack current command/constraint | Input | Current source / control layer |

Required classification in implementation and diagnostics:

- PyBaMM outputs: OCV_A/OCV_B and explicitly named loaded terminal-voltage outputs.
- Algebraic states: BusVoltage, BranchCurrent_A, BranchCurrent_B.
- Derived diagnostics: delta_OCV, delta_terminal_voltage, KCL residual, bus residual, equalization integrals.

## Candidate Physical Formulation

Documented target formulation (not implemented here):

- OCV_A - eta_A - Ia * Rpath_A = Vbus
- OCV_B - eta_B - Ib * Rpath_B = Vbus
- Ia + Ib = Ipack

During rest:

- Ipack = 0
- Ia = -Ib

Expected behavior discussion:

- If electrochemical states differ, OCV and overpotential terms may differ by cell.
- Branch currents should emerge from physically meaningful node-voltage and path constraints, not only from a potentially ambiguous terminal-voltage signal.
- As rest proceeds, branch currents should evolve consistently with state relaxation and path drops.
- Cases with nonzero OCV mismatch but near-zero terminal delta should be interpretable through explicit eta and path terms rather than treated as unresolved ambiguity.

Reviewer-safe note:

- This formulation defines physical intent, not validation. Parameterization and variable extraction must be verified against measurable or trusted references.

## Architecture Recommendation

### Option A: Keep Current Block As DiagnosticParallelApproximationBlock

Pros:

- Low complexity.
- Stable and fast for sweeps.
- Useful for observability and regression diagnostics.

Cons:

- Limited physical interpretability.
- Variable-semantics ambiguity remains.
- Inconsistent support for capacity-driven equalization claims under symmetric Rc.

Implementation risk:

- Low.

### Option B: Create PhysicalParallelCouplingBlock

Pros:

- Higher physical realism target.
- Explicit variable ownership (OCV, eta, path drop, bus node) improves interpretability.
- Better alignment with reviewer expectations for physics-based claims.

Cons:

- Higher complexity.
- Requires careful interface to PyBaMM outputs/state variables.
- Increased validation burden and potential numerical coupling risk.

Implementation risk:

- Medium to high, depending on variable accessibility and solver coupling strategy.

## Final Recommendation

Should a new physical parallel-cell model be designed?

- Yes, design should proceed at specification level now.
- No, physical validity should not yet be claimed from current Gates 3 to 7 evidence.

Reviewer-safe decision framing:

- Current evidence justifies a next-generation physical model design effort because it exposes persistent interpretation gaps and cross-gate tensions that cannot be resolved by residual checks alone.
- Current evidence does not justify claiming that present approximation outputs are physically validated equalization behavior.
- Recommended immediate path is:
  1. Keep current block as DiagnosticParallelApproximationBlock for baseline comparisons.
  2. Define and freeze variable taxonomy and logging semantics for the physical model interface.
  3. Design PhysicalParallelCouplingBlock with explicit OCV/eta/path/bus states and a short validation matrix before any long-cycle or aging studies.
