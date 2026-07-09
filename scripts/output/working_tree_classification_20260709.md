# working_tree_classification_20260709

## 1) Git Status (short)
Tracked modified:
- `experiment_report.py`
- `pybamm_cell_model.py`
- `simulation_engine.py`

Untracked: 77 entries (mostly under `scripts/output/`), plus:
- `AGING_METRIC_CONTRACT.md`
- `scripts/run_pybamm_degradation_diagnostics_smoke_10cycles.py`
- planning docs created for this branch

## 2) Concise Diff Summary (tracked modified)
- `experiment_report.py`: **546 insertions, 2 deletions (net-heavy additions)**
- `pybamm_cell_model.py`: **71 insertions**
- `simulation_engine.py`: **749 insertions, 1 deletion (net-heavy additions)**

(From `git diff --stat -- experiment_report.py pybamm_cell_model.py simulation_engine.py`)

## 3) Per-file Intent Classification (tracked modified)

### `experiment_report.py`
Why modified:
- Added Current-Sharing diagnostics sectioning and labels.
- Added proxy/effective resistance trend audits.
- Added degradation diagnostics tables and PyBaMM keyword availability reporting.
- Added metric-validity language for placeholder FCC/SOH and proxy disclaimers.

Bucket mapping:
- **Primary: Bucket B** (resistance/effective-resistance diagnostic reporting)
- Secondary overlap: metric-validity text expansions (still reporting scope)
- Option B baseline core logic: **No**
- Aging-divergence implementation logic: **No**

### `pybamm_cell_model.py`
Why modified:
- Added keyword-based variable search helper:
  - unit extraction from variable names
  - model variable key filtering by search terms
  - scalar diagnostics packaging for matched variables

Bucket mapping:
- **Primary: Bucket B** (diagnostic observability tooling)
- Option B baseline continuity core: **No direct change**
- Aging-divergence implementation logic: **No**

### `simulation_engine.py`
Why modified:
- Added broad degradation diagnostics pipeline:
  - selected variable list
  - full-cycle degradation snapshots/CSV/deltas
  - carry-over continuity logs and state snapshots
  - keyword variable availability report
- Extended cycle summary with:
  - `get_resistance` and `get_effective_resistance` capture fields
  - change percentages
  - artifact writers for degradation traces

Bucket mapping:
- **Primary: Bucket B** (diagnostics and reporting pipeline)
- **Partial: Bucket A candidate** only for continuity-observability helpers tied to Option B verification context
- Aging-divergence implementation logic: **No**
- Final label for this file right now: **Mixed B + (minor A context), but should be treated as B for commit boundary purposes**

## 4) Untracked Files Likely Output Artifacts (should remain uncommitted)
Classify as **Bucket D**:
- All `scripts/output/**` experiment/report folders and generated files (CSV/JSON/PNG/MD logs), including:
  - `scripts/output/aging_cycle_summary_*`
  - `scripts/output/experiment_report_*`
  - `scripts/output/full_cycle_aging_experiment_*`
  - `scripts/output/pybamm_aging_validation_*`
  - `scripts/output/pybamm_degradation_diagnostics_smoke_*`
  - `scripts/output/get_resistance_smoke_*`
  - `scripts/output/resistance_ownership_audit_*`
  - `scripts/output/phase3_logs/`
  - and similar generated artifacts

Non-output untracked items (not Bucket D by default):
- `AGING_METRIC_CONTRACT.md` (classification unclear without review)
- `scripts/run_pybamm_degradation_diagnostics_smoke_10cycles.py` (diagnostic script; Bucket B candidate)

## 5) Bucket C (new aging-divergence research docs only)
- `scripts/output/aging_divergence_research_plan_20260709.md`
- `scripts/output/branch_status_aging_divergence_research_20260709.md`

## 6) Recommended Smallest Clean Commit Boundary (before implementation)
Recommended minimal boundary:
1. **Commit C only** (research branch bootstrap docs):
   - `scripts/output/aging_divergence_research_plan_20260709.md`
   - `scripts/output/branch_status_aging_divergence_research_20260709.md`
2. Keep all Bucket D output artifacts uncommitted.
3. Defer Bucket B tracked code modifications (`experiment_report.py`, `pybamm_cell_model.py`, `simulation_engine.py`) to a separate diagnostics-focused commit (or leave unstaged) before starting divergence implementation.

This yields the cleanest start for Gate 1 without mixing diagnostics refactor and divergence-research planning.
