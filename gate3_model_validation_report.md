# Gate 3 Model Validation Report

## Scope

- Analysis only, using already generated Gate 3 outputs.
- No changes to run_simulation control logic.
- No changes to TrueParallelPackBlock equations.
- No aging experiments, no long-cycle studies, no 5.0Ah or 4.5Ah runs.
- Comparison limited to Gate 3A (symmetric Rc) and Gate 3B (small asymmetric Rc).

## Input Files Reviewed

- scripts/output/true_parallel_gate3_mismatch_smoke_20260713_163918/gate3a_symmetric_true_parallel_diagnostics.csv
- scripts/output/true_parallel_gate3_mismatch_smoke_20260713_163918/gate3b_asymmetric_true_parallel_diagnostics.csv
- scripts/output/true_parallel_gate3_mismatch_smoke_20260713_163918/gate3a_symmetric_cycle_summary.csv
- scripts/output/true_parallel_gate3_mismatch_smoke_20260713_163918/gate3b_asymmetric_cycle_summary.csv

## Metric Comparison

Definition notes:

- rest_soc_gap_start and rest_soc_gap_end are from first and last rest samples in each diagnostics file.
- integrated_abs_equalization_ah is integrated only within contiguous rest blocks, then summed.

| Metric | Gate 3A Symmetric Rc | Gate 3B Asymmetric Rc |
|---|---:|---:|
| max_abs_vdiff_rest [V] | 0.000000000000 | 0.009235254565 |
| max_abs_ia_rest [A] | 0.000000000000 | 0.043977402693 |
| max_abs_ib_rest [A] | 0.000000000000 | 0.043977402693 |
| rest_soc_gap_start [%] | 1.503401360544 | 0.423912618730 |
| rest_soc_gap_end [%] | 1.500000000000 | 0.656993697001 |
| rest_soc_gap_delta [%] | -0.003401360544 | +0.233081078271 |
| integrated_abs_equalization_ah [Ah] | 0.000000000000 | 0.012461095020 |
| max_abs_vbus_residual [V] | 0.000000000000 | 0.000000000001 |
| max_abs_current_balance_residual [A] | 0.000000000000 | 0.000000000000 |

## Rest Block Detail

Gate 3A rest block soc_gap deltas:

- Block 1: -0.003401360544
- Block 2: +0.003401360544
- Block 3: -0.003401360544

Gate 3B rest block soc_gap deltas:

- Block 1: +0.185823874219
- Block 2: -0.168332984115
- Block 3: +0.177123772195

Observation:

- Gate 3B shows mixed rest-block behavior rather than monotonic gap reduction.

## Engineering Interpretation

### A. Are rest currents physically small, moderate, or extremely large?

- Conclusion: Gate 3A rest current is zero. Gate 3B max rest branch current is about 0.044 A.
- Classification: Validated Fact

- Conclusion: Relative to about 5 Ah cell capacity, 0.044 A corresponds to about 0.009 C, which is small in magnitude.
- Classification: Plausible Hypothesis

- Conclusion: The current level alone does not validate physical contact-path realism.
- Classification: Not Yet Validated

### B. Does observed soc-gap reduction look physically plausible?

- Conclusion: Gate 3A has near-zero net change between first and last rest sample and no rest current.
- Classification: Validated Fact

- Conclusion: Gate 3B does not show consistent rest-gap reduction across blocks, and aggregate first-last rest gap increases.
- Classification: Validated Fact

- Conclusion: A claim of physically plausible rest-driven equalization under mild mismatch alone is not supported by this Gate 3 dataset.
- Classification: Validated Fact

### C. How strongly does Rc asymmetry affect observed equalization behavior?

- Conclusion: Introducing small Rc asymmetry changes rest behavior from fully locked zero-current to observable nonzero rest current.
- Classification: Validated Fact

- Conclusion: Rc asymmetry is a high-sensitivity observability lever in this approximation model.
- Classification: Plausible Hypothesis

### D. Would same conclusions likely hold if RcA equals RcB?

- Conclusion: In the observed symmetric Rc run, Va and Vb remained locked during rest and rest current stayed zero.
- Classification: Validated Fact

- Conclusion: Under RcA equals RcB in this current approximation setup, rest equalization observability may remain limited.
- Classification: Plausible Hypothesis

- Conclusion: Generalization beyond this exact setup is not proven.
- Classification: Not Yet Validated

### E. Behavior Attribution

Algebraic consistency effects:

- Near-zero KCL residual and near-zero bus residual in both Gate 3A and Gate 3B.
- Classification: Validated Fact

Diagnostic observability effects:

- Nonzero rest current appears in Gate 3B when intentional Rc asymmetry is introduced.
- Classification: Validated Fact

Possible physical effects:

- Small nonzero rest branch current in Gate 3B could be directionally consistent with balancing behavior, but physical realism is not established by this test alone.
- Classification: Not Yet Validated

## Reviewer Notes

- Gate 3A supports a reviewer-safe statement of observability limitation, not model failure.
- Gate 3B supports reviewer-safe statement of diagnostic observability under intentional asymmetry.
- Rc values used in Gate 3B are not validated physical contact-path resistance values.

## Should We Build A New Physical Parallel-Cell Model Now?

Evidence-based answer:

- From Gate 3 outputs alone, immediate commitment to a new physical model is not strictly required to explain current diagnostic behavior.
- Gate 3 already proves strong algebraic consistency and controllable observability behavior in the current approximation harness.
- At the same time, Gate 3 does not validate physically meaningful rest equalization under mild mismatch alone.

Decision statement:

- Build decision should be treated as Plausible Hypothesis rather than Validated Fact.
- Reviewer-safe recommendation is to keep the current conclusion at: diagnostic harness pass, physical validity not yet established.