# CCCV Root Cause Confirmation

## Scope

- Audit only.
- No code changes.
- No Sequence A changes.
- No KCL/KVL changes.
- No PyBaMM model changes.
- Evidence source: existing repository code and previously generated artifacts only.

## Executive Summary

The `4.20 V target / 4.20 V limit` configuration is a zero-headroom CCCV configuration in the controller layer.

- CV entry occurs when `v_max >= cv_entry_v_per_cell`.
- When `cv_entry_v_per_cell` defaults to `charge_voltage_target_v`, setting `target = 4.20 V` makes CV entry occur at the same voltage surface as the configured voltage limit.
- That does not make CV logically impossible.
- It does make voltage-limit termination an immediate competing condition at the same boundary where CV begins.

This explains why recent `4.20 / 4.20` runs can terminate by `max_voltage_reached` or `cv_safety_timeout`, while `4.19 / 4.20` runs more consistently terminate by `cv_taper_current`.

Important qualification:

- Historical artifacts show that `4.20 / 4.20` can still terminate by `cv_taper_current` in some runs.
- Therefore, `target = limit` is not an absolute barrier to taper completion.
- It is a fragile configuration that removes practical CV margin and makes charge termination highly sensitive to whether current is already below taper threshold when the 4.20 V surface is first reached.

Engineering verdict: **A, with qualification**.

- Root cause confirmed: `target = limit` removes practical CV margin.
- But this is not a strict impossibility proof for taper completion, because the current implementation allows `cv_taper_current` to overwrite a same-step voltage-limit candidate when taper conditions are already satisfied.

## 1. Exact Termination And Transition Conditions

### 1.1 CC -> CV transition

Source: [simulation_engine.py](simulation_engine.py)

Relevant logic:

- `cv_entry_v_per_cell` defaults to `charge_voltage_target_v` when not explicitly set.
- CV becomes active when `v_max >= cv_entry_v_per_cell`.

Code path:

- `SimulationConfig.__post_init__`: default `cv_entry_v_per_cell = charge_voltage_target_v`
- Charge-loop phase evaluation:
  - `if cv_mode_active or _at_or_above_with_tolerance(v_max, runtime_config.cv_entry_v_per_cell, runtime_config.cv_entry_abs_tol_v):`

Exact condition:

```text
Enter CV when:
v_max >= cv_entry_v_per_cell
```

With default config semantics:

```text
cv_entry_v_per_cell = charge_voltage_target_v
```

Therefore:

- If `target = 4.19`, CV entry surface is `4.19 V`.
- If `target = 4.20`, CV entry surface is `4.20 V`.

### 1.2 CV taper completion

Source: [simulation_engine.py](simulation_engine.py)

Exact condition from `_check_cv_termination(...)`:

```text
Terminate by cv_taper_current when:
v_avg >= v_target
AND
i_avg_abs <= taper_current_threshold
```

Where:

```text
v_avg = (va + vb) / 2
i_avg_abs = abs((ia + ib) / 2)
taper_current_threshold = cv_taper_current_threshold_a_fraction * capacity_ah
```

### 1.3 max_voltage_reached

Source: [simulation_engine.py](simulation_engine.py)

Exact controller boundary condition from `_cycle_end_reason(...)`:

```text
Terminate by max_voltage_reached when:
va >= charge_voltage_limit_v
OR
vb >= charge_voltage_limit_v
```

There is also an additional safety candidate in the charge loop:

```text
if v_max >= runtime_config.safety_max_cell_v:
    cycle_reason = "max_voltage_reached: charge_safety_max_cell_v: ..."
```

In practice, for the runs audited here, both controller-level limit handling and PyBaMM's own 4.20 V event surface reinforce the same ceiling behavior.

### 1.4 cv_safety_timeout

Source: [simulation_engine.py](simulation_engine.py)

Exact condition from `_check_cv_termination(...)`:

```text
Terminate by cv_safety_timeout when:
cv_duration_elapsed > cv_safety_timeout_s
```

## 2. Evidence Cases

### Case A

Configuration:

- `charge_voltage_target_v = 4.19 V`
- `charge_voltage_limit_v = 4.20 V`

Representative artifact:

- [scripts/output/experiment_report_20260702_171025_run1/experiment_report.json](scripts/output/experiment_report_20260702_171025_run1/experiment_report.json)
- [scripts/output/aging_cycle_summary_20260702_171025/cycle_summary.csv](scripts/output/aging_cycle_summary_20260702_171025/cycle_summary.csv)

Observed result for charge events:

- `termination_reason = cv_taper_current: V_avg=4.200V >= 4.19V AND I_avg_abs=0.0040A <= 0.2500A`

Confirmed facts:

- Taper threshold: `0.25 A`
- Final average current: `0.0040 A`
- Charge completion mode: `cv_taper_current`
- End voltage may still be `4.200 V`; taper completion does not require end voltage to stay below limit, only that taper conditions win at termination.

Unavailable from retained artifact set:

- exact CV entry timestamp
- exact CV exit timestamp
- exact first voltage-limit-hit timestamp

Because this case only retained event-level summary and report artifacts, not per-step charge trace.

### Case B

Configuration:

- `charge_voltage_target_v = 4.20 V`
- `charge_voltage_limit_v = 4.20 V`

Recent representative artifact:

- [scripts/output/experiment_report_20260716_164054_run1/experiment_report.json](scripts/output/experiment_report_20260716_164054_run1/experiment_report.json)
- [scripts/output/experiment_report_20260716_164054_run1/experiment_report.md](scripts/output/experiment_report_20260716_164054_run1/experiment_report.md)

Observed result:

- `termination_reason = max_voltage_reached: Charge end: at least one cell reached voltage limit (4.20 V, max=4.2000V)`

Supplemental same-config detailed trace artifact:

- [scripts/output/full_cycle_boundary_validation_20260701_135207_6cycles/report.json](scripts/output/full_cycle_boundary_validation_20260701_135207_6cycles/report.json)
- [scripts/output/full_cycle_boundary_validation_20260701_135207_6cycles/trace_with_degradation.csv](scripts/output/full_cycle_boundary_validation_20260701_135207_6cycles/trace_with_degradation.csv)

Observed same-config detailed charge event behavior:

- first `v_avg` reach of `4.20 V`: `18720 s`
- charge event ends: `20520 s`
- recorded reason in that artifact: `cv_safety_timeout`
- taper threshold: `0.15 A` for the 3.0 Ah cell-based case
- reported final average current in reason string: `0.0050 A`

This shows that `4.20 / 4.20` does not always terminate immediately at first CV entry. It can remain in CV and still end by timeout. But the important point is that the voltage-limit surface and CV-entry surface are coincident, so there is no controller-level voltage margin for a distinct CV hold band below the limit.

## 3. Can CV Meaningfully Exist When target = limit?

Yes, but only in a degenerate form.

With:

```text
charge_voltage_target_v = 4.20 V
charge_voltage_limit_v  = 4.20 V
```

the controller creates the following situation:

- CV entry begins when `v_max` reaches the `4.20 V` surface.
- Voltage-limit termination also becomes eligible when any cell reaches that same `4.20 V` surface.

So CV mode can still exist, but it has no controller-level voltage headroom between:

- the point where CV begins
- and the point where voltage-limit termination becomes eligible

Practical consequence:

- CV is no longer a stable voltage band below the hard limit.
- CV becomes a boundary regime at the same surface as a competing termination path.

## 4. Why target = limit Does Not Always Force max_voltage_reached

This is the critical nuance.

The charge loop checks candidates in this order:

1. `_cycle_end_reason(...)` may set `cycle_reason = max_voltage_reached`
2. if `cv_mode_active`, `_check_cv_termination(...)` may then overwrite `cycle_reason` with `cv_taper_current`

Therefore, a `4.20 / 4.20` run can still end as `cv_taper_current` if, at the same timestep where the 4.20 V boundary is reached, the average current is already below the taper threshold.

That exact behavior exists in historical artifacts.

Examples:

- [scripts/output/full_cycle_aging_experiment_20260701_143209_50cycles/report.json](scripts/output/full_cycle_aging_experiment_20260701_143209_50cycles/report.json)
  - `charge_voltage_target_v = 4.2`
  - charge cycles 18 and 28 terminated by `cv_taper_current: V_avg=4.200V >= 4.20V ...`

- [scripts/output/aging_cycle_summary_20260701_161308/aging_summary.json](scripts/output/aging_cycle_summary_20260701_161308/aging_summary.json)
  - charge event terminated by `cv_taper_current: V_avg=4.200V >= 4.20V ...`

So the zero-headroom hypothesis is about robustness, not absolute impossibility.

## 5. Comparison: 4.19 / 4.20 vs 4.20 / 4.20

### 5.1 CV headroom

Case A: `4.19 / 4.20`

- Headroom exists.
- Controller-level CV margin between entry and limit: about `10 mV`.

Case B: `4.20 / 4.20`

- Controller-level headroom is effectively `0 mV`.

### 5.2 CV dwell time

Case A:

- Exact dwell timestamps unavailable in retained artifacts.
- But taper completion confirms that a meaningful CV phase existed long enough for current to fall below threshold.

Case B:

- Detailed same-config artifact shows at least one charge event with about `1800 s` of CV duration before timeout.
- Recent run retained only end-state report and terminated by `max_voltage_reached`.

Interpretation:

- `4.20 / 4.20` does not eliminate dwell time.
- It makes dwell outcome unstable across runs.

### 5.3 Taper completion probability

Case A:

- High in the audited artifacts.
- Representative historical run terminates cleanly by `cv_taper_current`.

Case B:

- Lower and less stable.
- Historical artifacts show a mixture of:
  - `cv_taper_current`
  - `cv_safety_timeout`
  - recent `max_voltage_reached`

### 5.4 Voltage-limit termination probability

Case A:

- Lower as the primary final reason.
- Taper has margin to complete before hard limit becomes decisive.

Case B:

- Higher as a competing or final termination path.
- Because CV entry and limit share the same voltage surface.

## 6. Did Historical cv_taper_current Runs All Share target < limit?

No.

This is **not** supported by the retained artifacts.

Counterexamples exist where:

- `charge_voltage_target_v = 4.20 V`
- `charge_voltage_limit_v` is effectively the default `4.20 V`
- and the recorded `termination_reason` is still `cv_taper_current`

Examples:

- [scripts/output/full_cycle_aging_experiment_20260701_143209_50cycles/report.json](scripts/output/full_cycle_aging_experiment_20260701_143209_50cycles/report.json)
- [scripts/output/aging_cycle_summary_20260701_161308/aging_summary.json](scripts/output/aging_cycle_summary_20260701_161308/aging_summary.json)

Therefore:

- `target < limit` is sufficient to improve taper-completion behavior.
- It is not a necessary condition for `cv_taper_current` to appear in the current implementation.

## 7. Required Answers

### 7.1 What are the exact conditions?

- CC -> CV transition:
  - `v_max >= cv_entry_v_per_cell`
  - default `cv_entry_v_per_cell = charge_voltage_target_v`

- CV taper completion:
  - `v_avg >= charge_voltage_target_v`
  - `abs((ia + ib) / 2) <= cv_taper_current_threshold_a_fraction * capacity_ah`

- max_voltage_reached:
  - `va >= charge_voltage_limit_v` or `vb >= charge_voltage_limit_v`
  - plus a separate safety candidate when `v_max >= safety_max_cell_v`

- cv_safety_timeout:
  - `cv_duration_elapsed > cv_safety_timeout_s`

### 7.2 If target = 4.20 and limit = 4.20, can CV mode meaningfully exist?

Yes, but only as a zero-headroom boundary regime.

- CV can still activate.
- Voltage-limit logic becomes an immediate competing termination condition at the same voltage surface.

### 7.3 Compare 4.19 / 4.20 vs 4.20 / 4.20

- CV headroom:
  - `4.19 / 4.20`: non-zero
  - `4.20 / 4.20`: zero

- CV dwell time:
  - `4.19 / 4.20`: enough to support taper completion in audited historical runs
  - `4.20 / 4.20`: can exist, but outcome is unstable across runs

- taper completion probability:
  - `4.19 / 4.20`: higher
  - `4.20 / 4.20`: lower / fragile

- voltage-limit termination probability:
  - `4.19 / 4.20`: lower
  - `4.20 / 4.20`: higher

### 7.4 Did all historical `cv_taper_current` runs share `target < limit`?

No.

### 7.5 Engineering verdict

**A) Root cause confirmed: target = limit removes practical CV margin.**

Qualification:

- Confirmed as the root cause of fragile CCCV behavior.
- Not confirmed as an absolute explanation for every termination outcome, because the current arbitration allows a same-step taper completion to override a same-step voltage-limit candidate.

## Recommended Default Charging Configuration

Default recommendation:

- Use `charge_voltage_target_v < charge_voltage_limit_v`.

Rationale:

- Separates CV-entry semantics from hard voltage-limit semantics.
- Restores non-zero controller-level CV margin.
- Reduces direct competition between normal taper completion and safety-limit termination.
- Makes charge completion behavior more predictable across cell states, capacities, and current levels.
- Better matches the intended CCCV interpretation: enter CV before the hard limit, then taper current to completion.