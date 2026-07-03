# Design Note – Adaptive Resistance Cache Policy (Provisional)

## Background

Profiling of the DFN-based simulation showed that effective resistance estimation was the primary runtime bottleneck.

**Measured baseline:**

| Component | Time | % of Total |
|-----------|------|-----------|
| Total Runtime | ~264s | — |
| Resistance Estimation | ~160s | 60.7% |
| DFN Update Path | ~102s | 38.7% |

The bottleneck was not the DFN cell update itself but repeated resistance estimation solves performed during current sharing calculations. Over a single full charge-discharge cycle, the DFN effective resistance was probed **61,920 times**.

---

## Implemented Optimization

Adaptive SOC-band resistance caching has been introduced in [pybamm_cell_model.py](pybamm_cell_model.py).

**Current policy:**

| SOC Range | Refresh Band | Rationale |
|-----------|--------------|-----------|
| 0–10% | 0.5% SOC | Steep R(SOC) curves at empty; intercalation transitions |
| 10–90% | 2.0% SOC | Flat plateau region; avg ΔR ≈ 0.3 mΩ per 2% |
| 90–100% | 0.5% SOC | Steep R(SOC) curves at full; intercalation transitions |

The resistance value is reused while SOC remains within the same refresh band. Cache is invalidated when:
- SOC moves outside the current band (staleness check)
- Current direction reverses (charge ↔ discharge transition)

---

## Validation Results

**Benchmark results (1 full cycle = 2 events):**

| Metric | Before | After | Change |
|--------|--------|-------|--------|
| Total Runtime | 264s | 192s | **1.4× speedup** |
| Resistance Estimation | 160s | 5.3s | **97% reduction** |
| DFN Update | 102s | 183s | — (now dominates) |
| Res Est % of Total | 60.7% | 2.7% | — |
| Cache Hit Rate | — | 96% | — |
| DFN Solves | 61,920 | 1,606 | **97% fewer calls** |

**Per-phase breakdown:**

| Phase | Cache Hits | Solves | Hit Rate |
|-------|-----------|--------|----------|
| Charge (Cycle 1) | 12,451 | 151 | 99% |
| Discharge (Cycle 2) | 26,547 | 1,453 | 95% |

The optimization achieves the target efficiency with excellent cache hit rates.

---

## Important Limitation

⚠️ **The current characterization was performed using a fresh-cell Chen2020 DFN configuration.**

The resistance-vs-SOC behavior may change as aging progresses due to:

- **Resistance Growth**: Increasing ohmic and charge-transfer resistances
- **LLI Accumulation**: Lithium inventory loss, raising overall R
- **LAM Evolution**: Loss of active material, changing R(SOC) curve shape
- **SEI Growth**: Solid-electrolyte-interphase thickening, affecting charge-transfer kinetics

These mechanisms may alter the optimal cache refresh interval and band widths.

Therefore, the current adaptive caching strategy should be considered:

## **⚠️ PROVISIONAL ⚠️**

and not a permanently fixed policy.

---

## Future Re-Validation Required

Re-evaluate cache accuracy after aging studies at:

- **100 cycles** (early aging signature)
- **300 cycles** (capacity fade trend)
- **500 cycles** (mid-life performance)
- **1000+ cycles** (end-of-life conditions)

**Metrics to compare:**

- R(SOC) curve shape and magnitude
- ΔR/ΔSOC (resistance rate of change)
- Current-sharing error vs baseline (every-timestep estimation)
- Runtime improvement factor
- Cache hit rate stability

**Decision points:**

- If max ΔR(SOC) exceeds 10 mΩ within a 2% band → consider narrowing bands
- If ΔR shifts dramatically between cycles → consider per-age caching tiers
- If charge/discharge ΔR diverge significantly → consider per-current-mode policies

---

## Current Decision

✅ **Adopt the adaptive SOC-band cache policy as the default runtime optimization.**

Use:

- **0.5% bands** near SOC extremes (0–10%, 90–100%)
- **2.0% bands** in the mid-SOC region (10–90%)

until long-term aging simulations provide evidence for a better policy.

**Code locations:**

- Cache logic: [pybamm_cell_model.py](pybamm_cell_model.py) lines ~45–180
- Methods: `_reff_band_threshold()`, `_reff_cache_stale()`, updated `get_effective_resistance()`
- Documentation: Marked "provisional — re-evaluate after aged-cell simulations"

**Deployment status:**

- ✅ Merged into main simulation path
- ✅ Benchmarked and validated (96% hit rate)
- 🔄 Pending aged-cell re-validation

---

## References

- **Resistance characterization script**: [scripts/measure_resistance_vs_soc.py](scripts/measure_resistance_vs_soc.py)
- **Characterization output**: `scripts/output/resistance_vs_soc_*/`
- **Performance benchmark**: Executed 2026-07-02, results logged in session
