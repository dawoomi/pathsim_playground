# effective_resistance_aging_awareness_audit

## Objective
Determine whether `get_effective_resistance()` behaves as an aging-aware metric using **existing artifacts only**.

## Artifacts Used
1. `scripts/output/aging_cycle_summary_20260707_142601`
2. `scripts/output/aging_cycle_summary_20260707_142653`

For each artifact:
- `cycle_summary.csv`: event-level (includes `pack_get_effective_resistance_ohm`, `pack_get_resistance_ohm`)
- `full_cycle_degradation.csv`: full-cycle degradation signals (`lli_pct`, `lam_ne_pct`, `lam_pe_pct`, `sei_capacity_loss_ah`, `throughput_capacity_ah`)

Alignment method:
- Use `direction == Charge` rows from `cycle_summary.csv` as full-cycle endpoints.
- Map charge rows to `full_cycle = 1..N` and merge with `full_cycle_degradation.csv` by `full_cycle`.

## Computed Results

### Case A: `aging_cycle_summary_20260707_142601`
- Full cycles: 10
- Effective resistance:
  - first: `0.022702919578708`
  - last: `0.0217537656107972`
  - delta: `-0.0009491539679108013`
  - span: `0.0015012806972159003`
  - monotonic increasing: `False`
  - monotonic decreasing: `False`
  - sign changes in first differences: `6`
- SOC-proxy span (`pack_get_resistance_ohm`): `0.0001426532837116995`
- Span ratio (`effective span / SOC-proxy span`): `10.523982751423864`
- Correlations (Pearson r):
  - reff vs LLI: `-0.2474419804489311`
  - reff vs LAM_ne: `-0.24744392161741374`
  - reff vs LAM_pe: `NaN` (nearly constant LAM_pe)
  - reff vs SEI loss: `-0.2474439216224965`
  - reff vs throughput: `-0.24712649715094723`
  - reff vs SOC-proxy: `-0.9764371683610967`

### Case B: `aging_cycle_summary_20260707_142653`
- Full cycles: 10
- Effective resistance:
  - first: `0.0225557059296858`
  - last: `0.021629650214268`
  - delta: `-0.0009260557154177999`
  - span: `0.001346766324408201`
  - monotonic increasing: `False`
  - monotonic decreasing: `False`
  - sign changes in first differences: `7`
- SOC-proxy span (`pack_get_resistance_ohm`): `0.00012986773946510252`
- Span ratio (`effective span / SOC-proxy span`): `10.370291574760936`
- Correlations (Pearson r):
  - reff vs LLI: `0.3661771887396524`
  - reff vs LAM_ne: `NaN` (near-constant)
  - reff vs LAM_pe: `NaN` (constant)
  - reff vs SEI loss: `NaN` (constant)
  - reff vs throughput: `-0.3537589295904065`
  - reff vs SOC-proxy: `-0.9633682389207578`

## Answers to Requested Questions

1. Does effective resistance change more than expected SOC variation?
- **Yes in both artifacts** by span comparison.
- Evidence:
  - Case A ratio = `10.52x`
  - Case B ratio = `10.37x`
- Interpretation note: this indicates movement larger than the SOC-based proxy movement reference, but does not alone prove aging causality.

2. Does effective resistance correlate with LLI growth?
- **Weak and inconsistent evidence**.
- Case A: weak negative (`r = -0.247`)
- Case B: moderate positive (`r = 0.366`)
- Direction flips across artifacts; not robust.

3. Does effective resistance correlate with SEI growth?
- **Not supported as robust relationship**.
- Case A: weak negative (`r = -0.247`)
- Case B: not computable (`SEI` nearly constant, `r = NaN`).

4. Does effective resistance correlate with LAM growth?
- **Not supported as robust relationship**.
- LAM_ne: weak negative in Case A (`r = -0.247`), not computable in Case B (`NaN`).
- LAM_pe: effectively constant in both cases (`NaN` correlations).

5. Is effective resistance a valid candidate for aging-aware current-sharing?
- **Current evidence is insufficient for validation as aging-aware.**
- Reasons:
  - Non-monotonic behavior in both artifacts.
  - Weak/inconsistent correlations with LLI/LAM/SEI.
  - Strong anti-correlation with SOC-proxy (`r ~ -0.96 to -0.98`) suggests dominant non-aging dynamics in this window.

## Final Classification
**Inconclusive**

Rationale:
- Signal is dynamic and clearly not constant, but direct aging linkage is not stable across available artifacts.
- Existing evidence does not meet a robust standard for classifying `get_effective_resistance()` as aging-aware.
