# Gate 3 True Parallel Mild Mismatch Smoke Summary

## Note

This Gate 3 run uses the current TrueParallelPackBlock POC approximation.
The closed-form Va/Vb-based branch-current solve here is not presented as final physically coupled DFN truth.
Sign convention remains: positive branch current means discharge current from cell into pack.

## Configuration

- Cell A capacity [Ah]: 5.0
- Cell B capacity [Ah]: 4.9
- Initial SOC A/B [%]: 95.0/95.0
- Full cycles requested: 2
- Pack current magnitude [A]: 2.0
- dt [s]: 30.0
- Max cycle time [s]: 20000.0
- SOC bounds [%]: 20.0 to 80.0
- RcA/RcB [Ohm]: 0.1/0.11
- Rest after discharge [s]: 600.0
- Rest after charge [s]: 600.0
- Charge target [V]: 4.15
- CV taper fraction: 0.05

## Artifacts

- cycle_summary.csv: scripts/output/true_parallel_gate3_mismatch_smoke_20260713_163255/cycle_summary.csv
- true_parallel_diagnostics.csv: scripts/output/true_parallel_gate3_mismatch_smoke_20260713_163255/true_parallel_diagnostics.csv

## Questions

- Did both full cycles complete? YES (2/2)
- Did rest equalization occur? YES
- Did SOC gap decrease during rest? YES
- Did charge terminate normally instead of max cycle time? YES
- Did Cell B still hit lower SOC bound first? NO
- Did the Vbus residual checks pass? YES (max abs residual=8.882e-16 V)
- Any balancing-current clamp events? NO (count=0)
- Any balancing-current warning events? NO (count=0)

## Pass Criteria

- 2 full cycles complete: PASS
- Rest nonzero opposite-sign current when Va!=Vb: PASS
- SOC gap decreases during rest: PASS
- Ia + Ib ~= Ipack: PASS (max abs KCL residual=0.000e+00 A)
- Va - Ia*RcA ~= Vbus: PASS
- Vb - Ib*RcB ~= Vbus: PASS
- No max-cycle-time termination in charge: PASS

Overall Gate 3 result: PASS

## Termination Reasons

- Cycle 1 (Discharge): Discharge end: at least one cell reached lower SOC bound (20.0%)
- Cycle 2 (Charge): Charge end: at least one cell reached upper SOC bound (80.0%)
- Cycle 3 (Discharge): Discharge end: at least one cell reached lower SOC bound (20.0%)
- Cycle 4 (Charge): Charge end: at least one cell reached upper SOC bound (80.0%)
