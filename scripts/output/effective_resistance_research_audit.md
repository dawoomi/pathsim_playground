# effective_resistance_research_audit

## Scope and Data Availability
- Request: use existing 100-cycle artifacts and evaluate whether `get_effective_resistance()` contains degradation information.
- Verified 100-cycle artifact exists:
  - `scripts/output/experiment_report_20260706_221045_run1/experiment_report.json`
  - Runtime metadata: `cycles_requested=100`, `cycles_completed=100`, `events_requested=200`, `events_executed=200`.
- Limitation discovered in existing 100-cycle artifacts:
  - `scripts/output/aging_cycle_summary_20260706_221045/cycle_summary.csv` (200 rows, event-level) does **not** include:
    - `pack_get_effective_resistance_ohm`
    - `pack_get_resistance_ohm`
    - `lli_pct`, `lam_ne_pct`, `lam_pe_pct`, `sei_capacity_loss_ah`, `throughput_capacity_ah`
- Therefore, requested direct correlation using 100-cycle artifact alone is not computable with currently stored columns.

## Best-available Evidence Used (existing artifacts only)
Because `get_effective_resistance()` was added to report artifacts later, the only existing artifact containing both effective-resistance trend and degradation diagnostics is:
- `scripts/output/pybamm_degradation_diagnostics_smoke_10cycles_20260707_142441/aging_on/experiment_report.json`
- Companion markdown:
  - `scripts/output/pybamm_degradation_diagnostics_smoke_10cycles_20260707_142441/aging_on/experiment_report.md`

This is **not** a 100-cycle dataset. Conclusions below are therefore bounded to this available window.

## Extracted Signals
From `current_sharing_diagnostics.proxy_rows` (10 full cycles, aging ON):
- `effective_resistance_ohm` series:
  - 0.022702920, 0.021201639, 0.022160259, 0.021640185, 0.021826697,
    0.021877689, 0.021852753, 0.021715830, 0.021903284, 0.021753766
- First -> last delta: `-0.0009491539679107319` Ohm
- Min/max/span: `0.021201638881492135` / `0.022702919578708024` / `0.0015012806972158899` Ohm
- Linear slope: `-3.129884454560903e-05` Ohm/cycle
- First-difference range: `[-0.0015012806972158899, 0.0009586197594391166]`
- Sign changes in first differences: `6`

From same artifact degradation diagnostics (cell A, initial/final/delta):
- Loss of lithium inventory [%]:
  - `0.15094585441639197 -> 0.15100135983314544` (delta `+5.550541675347631e-05`)
- Loss of active material in negative electrode [%]:
  - `0.0063963847225920745 -> 0.006398718308062712` (delta `+2.333585470637445e-06`)
- Loss of active material in positive electrode [%]:
  - `-2.842170943040401e-14 -> -2.842170943040401e-14` (delta `0.0`)
- Loss of capacity to negative SEI [A.h]:
  - `0.011250314790982154 -> 0.011254419230006833` (delta `+4.104439024679024e-06`)
- Throughput capacity [A.h]:
  - keyword-scan table did not expose a scalar for direct correlation in this report path (`None` in this extraction).

Reference SOC-window proxy movement (same run):
- `soc_based_current_sharing_resistance_proxy_ohm` span:
  - min/max/span = `0.03058651085240143` / `0.030729164136113166` / `0.0001426532837117342` Ohm
- Effective/span ratio vs SOC-proxy span:
  - `0.0015012806972158899 / 0.0001426532837117342 = 10.523982751421231`
- Pearson correlation (`effective_resistance_ohm` vs SOC-proxy):
  - `-0.9764371683610866`

## Questions Answered

### 1. Does effective resistance change monotonically?
- Answer: **No** (in available artifact).
- Evidence:
  - `REFF_MONO_INC=False`, `REFF_MONO_DEC=False`
  - first-difference sign changes = `6`
  - despite negative overall slope, intra-cycle oscillation is clear.

### 2. Does effective resistance correlate with LLI / LAM / SEI loss?
- Strict answer on 100-cycle artifact: **Not computable** from existing stored columns (effective resistance not recorded there).
- Best-available (10-cycle artifact) qualitative reading:
  - LLI/LAM_ne/SEI all drift upward slightly over the window,
  - while effective resistance oscillates with a net decrease.
  - This does **not** provide evidence of a stable positive aging correlation in the observed window.
- Quantitative direct correlation coefficients vs LLI/LAM/SEI were not computed from per-cycle aligned vectors in this artifact format (degradation values are endpoint diagnostics in this report path).

### 3. Is observed resistance movement larger than expected SOC-window variation?
- Using available proxy as SOC-window reference in same run:
  - Effective resistance span = `0.0015012806972158899` Ohm
  - SOC-based proxy span = `0.0001426532837117342` Ohm
  - Ratio = `10.523982751421231`
- Answer (for this artifact): **Yes, larger** than this SOC-proxy movement reference.
- Important caveat:
  - This does not by itself prove aging-causality; it only shows larger dynamic variation than the chosen SOC-proxy baseline in this window.

### 4. Can effective resistance be considered an aging-aware metric?
- With current existing artifacts:
  - **Not yet validated as an aging-aware metric**.
- Reason:
  - Required 100-cycle aligned correlation evidence is missing from stored columns.
  - Available 10-cycle window shows non-monotonic behavior and no clear direct linkage evidence to monotonic degradation drifts.

## Final Assessment
- `get_effective_resistance()` currently has observable dynamics and is useful as a runtime electrical diagnostic.
- From available artifacts, it cannot yet be promoted to a validated aging-aware KPI.
- A definitive answer requires an artifact that stores per-cycle aligned vectors for:
  - `pack_get_effective_resistance_ohm`
  - `LLI`, `LAM_ne`, `LAM_pe`, `SEI capacity loss`, `throughput`
  over the same 100-cycle timeline.
