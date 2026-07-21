# Network-Cell Coupling Sequence Review

## Purpose
This document reviews solve/update ordering for coupling:
- PathSim algebraic network solve (`Ia`, `Ib`, `Vbus`)
- current-driven PyBaMM cell wrappers (`update(current, dt)`)

Scope is architecture analysis only.

## Confirmed Context
- PathSim can solve `Ia`, `Ib`, `Vbus` using algebraic KCL/KVL constraints.
- PyBaMM cell wrapper is current-driven.
- Equalization current emerges from network equations, not from cell wrapper internals.
- Existing current-splitting architecture cannot produce spontaneous rest equalization when `Ipack = 0`.

## Candidate Sequences

### Candidate Sequence A (Sample Then Solve Then Apply)
1. Sample `Va_n`, `Vb_n` from current cell states at `t_n`.
2. Solve algebraic network at `t_n`:
   - `Ia_n + Ib_n = Ipack_n`
   - `Vbus_n = Va_n - Ia_n * RcA`
   - `Vbus_n = Vb_n - Ib_n * RcB`
3. Apply solved `Ia_n`, `Ib_n` to cell wrappers.
4. Advance cell states from `t_n` to `t_{n+1}`.

Interpretation:
- Instantaneous variables: `Ia_n`, `Ib_n`, `Vbus_n`.
- Lagged variables: none at solve time; currents are solved from same-time sampled voltages.

### Candidate Sequence B (Advance First, Then Solve For Next Step)
1. Advance cells first using previous currents.
2. Sample `Va`, `Vb` after advance.
3. Solve network now.
4. Apply solved currents on next step.

Interpretation:
- `Va`, `Vb` are effectively post-update values.
- `Ia`, `Ib` are one-step delayed when applied.

### Candidate Sequence C (Implicit Monolithic Coupled Solve)
- Solve cell dynamics and network unknowns in one implicit system per step.

Interpretation:
- No explicit lag if fully converged.
- Requires deeper equation-level integration between PyBaMM states and network constraints.

## Comparative Evaluation

### Consistency
- Sequence A: High consistency for explicit partitioned coupling. Network and sampled voltages share same step boundary.
- Sequence B: Medium/low consistency due to step-lag mismatch (currents computed from a different timing than applied).
- Sequence C: Highest theoretical consistency if fully implemented.

### Causality
- Sequence A: Causal and clear. Voltage sample drives same-step network solve, then current drives forward update.
- Sequence B: Causal but delayed. Adds intentional lag between solve and actuation.
- Sequence C: Causal but tightly coupled; harder to preserve clear ownership boundaries.

### Numerical Stability
- Sequence A: Typically stable for short explicit partitioned stepping; may need timestep limits near steep voltage regions.
- Sequence B: Can introduce artificial damping or phase lag; can hide or distort equalization transients.
- Sequence C: Potentially best stability and fidelity, but sensitive to initialization and nonlinear convergence.

### Implementation Complexity
- Sequence A: Low to medium. Fits current wrapper contract and adapter pattern.
- Sequence B: Low implementation effort, but poorer physical timing fidelity.
- Sequence C: High complexity. Requires implicit co-simulation design beyond current scope.

## Timing and Variable Ownership Resolution

### Which variable is lagged?
- Sequence A (recommended): none in the network solve itself; cell state is naturally advanced over the timestep after current application.
- Sequence B: branch current is effectively lagged by one step.
- Sequence C: no explicit lag (if converged).

### Which variable is solved instantly?
- `Ia`, `Ib`, `Vbus` are solved instantaneously by algebraic constraints at each step boundary.

### When are `Va` and `Vb` sampled?
- Recommended (Sequence A): sampled at step start, from cell states at `t_n`, before network solve.

### When are `Ia` and `Ib` applied?
- Recommended (Sequence A): immediately after algebraic solve, over interval `[t_n, t_{n+1}]` in `cell.update(current, dt)`.

## Recommended Sequence
Use Sequence A as baseline for current architecture research.

Reason:
- Matches current-driven wrapper contract.
- Preserves clear ownership boundaries.
- Avoids one-step current lag in Sequence B.
- Avoids high complexity of implicit monolithic Sequence C.

## System Timing Diagram

```text
t_n

Cell State (x_n)
    ↓ sample
Va_n, Vb_n
    ↓ algebraic solve
Ia_n, Ib_n, Vbus_n
    ↓ apply currents
Cell Update over dt
    ↓
t_{n+1}
Cell State (x_{n+1})
```

## Ownership Table

| Layer | Owns | Inputs | Outputs |
|---|---|---|---|
| PyBaMM | Cell electrochemical physics | `Ia`, `Ib`, `dt`, previous cell state | `Va`, `Vb`, `SOC`, capacity/resistance diagnostics |
| PathSim | Network algebraic physics | `Va`, `Vb`, `RcA`, `RcB`, `Ipack` | `Ia`, `Ib`, `Vbus`, KCL/KVL residuals |
| Adapter | Coupling sequence and timing contract | PyBaMM sampled voltages + PathSim solved currents | Deterministic ordering, phase-tagged logging, current injection into cell updates |

## Failure Modes and Risks

### Algebraic loop risk
- Risk: circular dependency if voltage sampling and current application are not phase-separated.
- Mitigation: enforce Sequence A phase boundaries and explicit sampling timestamps.

### Stale voltage risk
- Risk: using outdated `Va`, `Vb` for current solve during rapid dynamics.
- Mitigation: reduce timestep and log sample time tags.

### Stale current risk
- Risk: Sequence B introduces one-step lag in applied current.
- Mitigation: avoid Sequence B for primary validation.

### Convergence risks
- Risk: nonlinear solver sensitivity in algebraic solve under extreme parameter values.
- Mitigation: bounded resistances, residual monitoring, robust initial guess carry-over.

### Timestep sensitivity
- Risk: large `dt` can distort equalization transient and sign transitions.
- Mitigation: timestep sweep in validation plan and residual-trend checks.

## Non-Goals
- No implementation in this review.
- No new solver development.
- No production code changes.
- Architecture review only.

## Conclusion
For current project constraints, Sequence A is the correct baseline coupling order:
- sample `Va`, `Vb` at `t_n`
- solve `Ia`, `Ib`, `Vbus` at `t_n`
- apply solved currents to current-driven PyBaMM wrappers over `dt`

This gives the best balance of causality, consistency, stability, and implementation tractability without changing production architecture.
