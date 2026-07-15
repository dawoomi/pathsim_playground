# TrueParallelPackBlock Voltage/Current Variable Audit

## 1) Executive Summary

This audit reviews variable definitions and evidence across Gate 3 to Gate 6 to determine what Va, Vb, Vbus, Ia, and Ib mean in the current implementation.

Key reviewer-safe conclusions:

- The current block is algebraically consistent for its own equations (near-zero KCL and bus residuals in Gates 3 to 5).
- Algebraic residual pass does not, by itself, validate physical coupling realism.
- Va and Vb used in the branch-current solve are values returned by each cell model via get_voltage at solve time, not explicit OCV terms.
- The implementation does not expose an explicit decomposition into OCV and overpotential terms, so the interpretation
  OCV_A - eta_A - Ia*RcA = Vbus
  OCV_B - eta_B - Ib*RcB = Vbus
  cannot be directly validated from current logs.
- Evidence supports using the current block as a diagnostic approximation. Capacity-mismatch-only equalization is not directly validated as a physical claim.

Primary sources reviewed:

- [true_parallel_pack_block.py](true_parallel_pack_block.py)
- [simulation_engine.py](simulation_engine.py)
- [scripts/run_true_parallel_gate3_mismatch_smoke.py](scripts/run_true_parallel_gate3_mismatch_smoke.py)
- [scripts/run_true_parallel_gate4_boundary_sweep.py](scripts/run_true_parallel_gate4_boundary_sweep.py)
- [scripts/run_true_parallel_gate5_voltage_divergence.py](scripts/run_true_parallel_gate5_voltage_divergence.py)
- [scripts/run_true_parallel_gate6_capacity_to_voltage.py](scripts/run_true_parallel_gate6_capacity_to_voltage.py)
- [scripts/output/true_parallel_gate3_mismatch_smoke_20260713_163918/gate3_true_parallel_summary.md](scripts/output/true_parallel_gate3_mismatch_smoke_20260713_163918/gate3_true_parallel_summary.md)
- [gate3_model_validation_report.md](gate3_model_validation_report.md)
- [scripts/output/true_parallel_gate4_boundary_sweep_20260713_181029/gate4_boundary_sweep_summary.md](scripts/output/true_parallel_gate4_boundary_sweep_20260713_181029/gate4_boundary_sweep_summary.md)
- [scripts/output/true_parallel_gate4_boundary_sweep_20260713_181029/gate4_boundary_sweep_results.csv](scripts/output/true_parallel_gate4_boundary_sweep_20260713_181029/gate4_boundary_sweep_results.csv)
- [scripts/output/true_parallel_gate5_voltage_divergence_20260713_182848/gate5_voltage_divergence_summary.md](scripts/output/true_parallel_gate5_voltage_divergence_20260713_182848/gate5_voltage_divergence_summary.md)
- [scripts/output/true_parallel_gate5_voltage_divergence_20260713_182848/gate5_voltage_divergence_results.csv](scripts/output/true_parallel_gate5_voltage_divergence_20260713_182848/gate5_voltage_divergence_results.csv)
- [scripts/output/true_parallel_gate6_capacity_to_voltage_20260713_183428/gate6_capacity_to_voltage_summary.md](scripts/output/true_parallel_gate6_capacity_to_voltage_20260713_183428/gate6_capacity_to_voltage_summary.md)
- [scripts/output/true_parallel_gate6_capacity_to_voltage_20260713_183428/gate6_capacity_to_voltage_results.csv](scripts/output/true_parallel_gate6_capacity_to_voltage_20260713_183428/gate6_capacity_to_voltage_results.csv)

## 2) Variable Ownership Map

| Variable | Owner | Created/Read | Updated | Where Logged |
|---|---|---|---|---|
| Ipack | CurrentSource input to block | Read from block input in block update | Per simulation step by control schedule | Block history and diagnostics CSV |
| Va, Vb (solve-time) | Cell models via get_voltage | Read at start of TrueParallelPackBlock.update | Not solved as unknowns in block | Block history as v_a_v, v_b_v |
| Ia, Ib | TrueParallelPackBlock algebraic solve | Computed from Va, Vb, Ipack, Rc | Recomputed every update | Block outputs and history |
| Vbus | TrueParallelPackBlock algebraic expression | Computed as Va - Ia*RcA | Recomputed every update | Block output and history |
| SOC_A, SOC_B | Cell models | Queried from cells | Updated after cell_a.update and cell_b.update | Block outputs/history and result traces |
| OCV_A, OCV_B | Not part of block physics | Only in Gate 6 as separate proxy estimate from new zero-current-initialized cell objects | Not fed back into block | Gate 6 results CSV only |

Important timing note:

- In [true_parallel_pack_block.py](true_parallel_pack_block.py), Va and Vb are read before cell_a.update and cell_b.update in the same step.
- In [simulation_engine.py](simulation_engine.py), trace Va and Vb are sampled through pack_block.cell_a.get_voltage and pack_block.cell_b.get_voltage after timestep execution.
- Gate 3 to Gate 5 diagnostics use block history values generated at block update time. Gate 6 additionally uses rest boundary snapshots from result.rest_intervals.

## 3) Equation Interpretation Map

Current implemented solve in [true_parallel_pack_block.py](true_parallel_pack_block.py):

- Ia = (Va - Vb + Ipack*RcB)/(RcA + RcB)
- Ib = (Vb - Va + Ipack*RcA)/(RcA + RcB)
- Vbus = Va - Ia*RcA

Interpretation status:

- Va and Vb are get_voltage outputs from each cell object at solve time.
- The equations do not explicitly reference OCV, eta, diffusion overpotential, or explicit internal node states.
- Therefore the implemented driving term for cross-current is Va - Vb as supplied by get_voltage, not explicit OCV_A - OCV_B.

## 4) Direct Answers to Q1 to Q6

### Q1. Where are Va, Vb, Vbus, Ia, Ib created and updated?

- Va and Vb are read from cell_a.get_voltage and cell_b.get_voltage inside block update.
- Ia and Ib are computed in the same block update from Va, Vb, Ipack, RcA, RcB.
- Vbus is then computed from Va and Ia.
- Ia, Ib, Va, Vb, Vbus are recorded in block history and emitted on outputs.
- Simulation traces also record Va and Vb each timestep through cell.get_voltage calls in simulation engine.

### Q2. At the moment branch current is computed, are Va and Vb already constrained to the same bus voltage?

- Not explicitly in the same-step solve.
- Va and Vb are sampled first, then branch currents are solved from their difference.
- They may be numerically equal at some operating points due to prior trajectory/state, but that equality is not imposed as an independent precondition in the solver input.

### Q3. Is the model using terminal-voltage difference or OCV/internal-voltage difference as the cross-charge driving term?

- It uses Va - Vb from get_voltage outputs.
- It does not use an explicit OCV/internal-voltage difference term in the block equations.
- OCV values appear only in Gate 6 as external proxy estimates and are not part of branch-current solve inputs.

### Q4. Why did Gate 5 show SOC-mismatch equalization under symmetric Rc, while Gate 6 showed capacity-induced OCV mismatch but Va-Vb = 0?

Evidence:

- Gate 5 symmetric Rc cases include nonzero initial_voltage_gap_abs_v and nonzero max_abs_vdiff_rest with nonzero rest currents.
- Gate 6 shows nonzero OCV gap in B/C but Va-Vb before rest equals 0 in B/C at the selected boundary.

Reviewer-safe interpretation:

- Gate 5 applies direct SOC mismatch between cells, which can produce nonzero Va-Vb in the modeled terminal-voltage signal used by the solver.
- Gate 6 starts with equal SOC and introduces only capacity mismatch; at the measured boundary, modeled terminal voltages can be equal while separately estimated OCV proxy differs.
- This is consistent with Va-Vb representing the modeled terminal signal at that moment, while OCV proxy is a separate construct not coupled into block equations.
- Therefore Gate 6 does not directly validate capacity-mismatch-only equalization through the current driving term.

### Q5. Does the current implementation have clean physical interpretation as OCV-eta-IaRc = Vbus, or is it algebraic approximation?

- Current evidence supports algebraic diagnostic approximation.
- A clean physical decomposition into OCV and eta terms is not directly observable from current variables/CSV schema.
- Residual passes confirm internal algebraic consistency of the chosen equations, not full physical validation.

### Q6. What minimal information is missing before designing a new physical parallel-cell model?

Minimum missing items:

- Explicit, logged voltage taxonomy at each step: OCV, loaded terminal voltage, branch-drop-adjusted node voltage, and bus voltage.
- Unambiguous timestamp semantics for each logged variable (pre-solve, post-solve, post-cell-update, pre-rest, post-rest).
- Direct PyBaMM-native OCV extraction path (not only proxy reconstruction).
- Clear declaration of what get_voltage represents under dynamic branch current and after lifecycle reinitialize transitions.
- Calibration targets for contact/path resistance and validation acceptance criteria against physical measurements.

## 5) Evidence from Gates 3 to 6

### Gate 3

- Symmetric Rc case: rest equalization observable = NO; residual checks PASS.
- Small asymmetric Rc case: rest equalization observable = YES; residual checks PASS.
- Gate 3 summary explicitly warns asymmetry case is observability, not final physical truth.

### Gate 4

- Capacity mismatch sweep with symmetric Rc: max_abs_vdiff_rest = 0 and max_abs_ia_rest = 0 across capacity mismatch cases.
- Same capacities with asymmetric Rc produce nonzero rest equalization metrics.
- Summary classifies asymmetric-Rc observability as diagnostic, not physical validation.

### Gate 5

- Symmetric Rc with direct SOC mismatch: nonzero initial voltage gap, nonzero rest voltage difference, nonzero equalization currents in cases B to F.
- Trend monotonicity is reported as inconsistent for some questions.
- Physical realism remains not yet validated.

### Gate 6

- Capacity mismatch at same initial SOC: nonzero OCV proxy gaps in B/C, but Va-Vb before rest remains 0 in B/C at selected measurement point.
- Supports that OCV proxy and modeled terminal voltage can diverge conceptually in current instrumentation.

## 6) Contradiction or Tension Points

- Tension A: Gate 5 indicates symmetric-Rc SOC-mismatch equalization is observable, but Gate 4 symmetric-Rc capacity mismatch sweep shows zero rest equalization metrics.
- Tension B: Gate 6 reports nonzero OCV proxy gap with Va-Vb = 0 at rest boundary.
- Tension C: Diagnostics mix values from block history and simulation/rest snapshots with different sampling timing, which can blur interpretation if treated as one voltage definition.

These tensions are not proof of model failure. They indicate variable-definition ambiguity and instrumentation limits for physical interpretation.

## 7) Classification

### Validated Fact

- Ia, Ib, Vbus are solved algebraically in TrueParallelPackBlock from Va, Vb, Ipack, RcA, RcB.
- Residual metrics are near zero in Gate 3 to Gate 5 outputs.
- Gate 6 OCV fields are external proxy estimates and not direct inputs to branch-current solve.
- Gate 4 symmetric-Rc capacity mismatch rows show zero rest equalization metrics in provided outputs.

### Plausible Hypothesis

- Va and Vb used by the solver behave as modeled terminal-voltage signals that may be bus-locked at some boundaries.
- The current block can be useful as a diagnostic approximation for comparative sweeps and observability checks.

### Not Validated

- Full physical claim that capacity mismatch alone produces physically realistic equalization in this implementation.
- Direct physical mapping of current variables to explicit OCV and overpotential decomposition without additional instrumentation.

## 8) Recommendation

Primary recommendation:

- Keep current block as diagnostic approximation for controlled comparative studies.

Secondary recommendation:

- Refactor variable naming and logging schema before any new physical model design.
  - Suggested naming split:
    - v_cell_solve_input_a_v, v_cell_solve_input_b_v
    - v_cell_post_update_a_v, v_cell_post_update_b_v
    - v_ocv_proxy_a_v, v_ocv_proxy_b_v
    - v_bus_solved_v
  - Add explicit sampling phase tags in diagnostics.

Decision on new physical model design:

- Do not treat current evidence as physical validation.
- Proceed to new physical parallel model design only after voltage-definition instrumentation is cleaned and the missing information listed in Q6 is captured.
