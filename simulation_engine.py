"""Simulation engine for charge/discharge cycles and termination handling."""

from __future__ import annotations

import csv
import json
import math
from datetime import datetime
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, List

from pathsim import Simulation


DEGRADATION_DIAGNOSTIC_VARIABLES = [
    "Discharge capacity [A.h]",
    "Throughput capacity [A.h]",
    "Negative electrode capacity [A.h]",
    "Positive electrode capacity [A.h]",
    "Total lithium capacity [A.h]",
    "LLI [%]",
    "Loss of lithium inventory [%]",
    "Loss of lithium inventory, including electrolyte [%]",
    "LAM_ne [%]",
    "LAM_pe [%]",
    "Loss of active material in negative electrode [%]",
    "Loss of active material in positive electrode [%]",
    "Loss of capacity to negative SEI [A.h]",
    "Negative SEI thickness [m]",
    "Positive SEI thickness [m]",
    "Negative electrode SEI interfacial current density [A.m-2]",
    "Resistance [Ohm]",
    "Local ECM resistance [Ohm]",
    "X-averaged negative electrode resistance [Ohm.m2]",
    "X-averaged positive electrode resistance [Ohm.m2]",
]

PYBAMM_DIAGNOSTIC_SEARCH_TERMS = [
    "resistance",
    "overpotential",
    "sei",
    "loss of lithium",
    "loss of active material",
    "plating",
    "electrolyte",
    "ohmic",
]

# Requested full-cycle degradation movement checks (display label -> PyBaMM key)
FULL_CYCLE_DEGRADATION_LOG_VARIABLES = [
    ("Loss of lithium inventory [%]", "Loss of lithium inventory [%]"),
    ("LAM_ne [%]", "LAM_ne [%]"),
    ("LAM_pe [%]", "LAM_pe [%]"),
    ("Resistance [Ohm]", "Resistance [Ohm]"),
    ("Loss of capacity to negative SEI [Ah]", "Loss of capacity to negative SEI [A.h]"),
    ("Throughput capacity [Ah]", "Throughput capacity [A.h]"),
]


def _safe_cell_solution_scalar_last(cell: Any, variable_name: str) -> tuple[float | None, str | None]:
    """Return last scalar value for a PyBaMM variable, or unavailable reason."""
    if cell is None:
        return None, "Cell unavailable"
    if not getattr(cell, "_pybamm_enabled", False):
        return None, "PyBaMM disabled for this cell"
    solution = getattr(cell, "_solution", None)
    if solution is None:
        return None, "No PyBaMM solution"

    try:
        entries = solution[variable_name].entries
    except Exception as exc:
        return None, f"Read failed: {exc}"

    try:
        value = float(entries[-1])
    except Exception:
        return None, "Non-scalar or non-float variable"

    if not math.isfinite(value):
        return None, "Non-finite value"
    return value, None


def _capture_cycle_state_snapshot(parallel_pack: Any) -> dict[str, Any]:
    """Capture per-cell degradation values and model/sim/solution IDs."""
    snapshot: dict[str, Any] = {}
    for cell_key, cell in (("cell_a", getattr(parallel_pack, "cell_a", None)), ("cell_b", getattr(parallel_pack, "cell_b", None))):
        sim_obj = getattr(cell, "_sim", None) if cell is not None else None
        model_obj = getattr(sim_obj, "model", None) if sim_obj is not None else None
        solution_obj = getattr(cell, "_solution", None) if cell is not None else None

        row = {
            "model_id": None if model_obj is None else id(model_obj),
            "simulation_id": None if sim_obj is None else id(sim_obj),
            "solution_id": None if solution_obj is None else id(solution_obj),
            "variables": {},
        }
        for display_name, variable_name in FULL_CYCLE_DEGRADATION_LOG_VARIABLES:
            value, reason = _safe_cell_solution_scalar_last(cell, variable_name)
            row["variables"][display_name] = {
                "value": value,
                "unavailable_reason": reason,
            }
        snapshot[cell_key] = row
    return snapshot


def _format_snapshot_value(snapshot: dict[str, Any], cell_key: str, display_name: str) -> str:
    payload = snapshot.get(cell_key, {}).get("variables", {}).get(display_name, {})
    value = payload.get("value")
    reason = payload.get("unavailable_reason")
    if value is None:
        return f"N/A ({reason})"
    return f"{float(value):.10g}"


def _log_cycle_state_block(label: str, snapshot: dict[str, Any]) -> None:
    """Print requested cycle degradation state block."""
    print(f"{label}:")
    for display_name, _ in FULL_CYCLE_DEGRADATION_LOG_VARIABLES:
        val_a = _format_snapshot_value(snapshot, "cell_a", display_name)
        val_b = _format_snapshot_value(snapshot, "cell_b", display_name)
        print(f"    {display_name}: CellA={val_a}, CellB={val_b}")

    for cell_key, label_name in (("cell_a", "Cell A"), ("cell_b", "Cell B")):
        cell_info = snapshot.get(cell_key, {})
        print(
            f"    {label_name} IDs: "
            f"model id={cell_info.get('model_id')}, "
            f"simulation id={cell_info.get('simulation_id')}, "
            f"solution id={cell_info.get('solution_id')}"
        )


def _log_transition_delta(prev_end_snapshot: dict[str, Any], next_start_snapshot: dict[str, Any], prev_cycle_index: int) -> dict[str, Any]:
    """Log and return carry-over deltas from Cycle N End -> Cycle N+1 Start."""
    transition: dict[str, Any] = {
        "from_full_cycle": int(prev_cycle_index),
        "to_full_cycle": int(prev_cycle_index + 1),
        "variables": {},
    }
    print(f"Carry-Over Check: Cycle {prev_cycle_index} End -> Cycle {prev_cycle_index + 1} Start")

    def _fmt(v: float | None) -> str:
        return "N/A" if v is None else f"{float(v):.10g}"

    for display_name, _ in FULL_CYCLE_DEGRADATION_LOG_VARIABLES:
        pa = prev_end_snapshot.get("cell_a", {}).get("variables", {}).get(display_name, {}).get("value")
        pb = prev_end_snapshot.get("cell_b", {}).get("variables", {}).get(display_name, {}).get("value")
        na = next_start_snapshot.get("cell_a", {}).get("variables", {}).get(display_name, {}).get("value")
        nb = next_start_snapshot.get("cell_b", {}).get("variables", {}).get(display_name, {}).get("value")
        da = None if pa is None or na is None else float(na) - float(pa)
        db = None if pb is None or nb is None else float(nb) - float(pb)

        transition["variables"][display_name] = {
            "cell_a_end": pa,
            "cell_a_next_start": na,
            "cell_a_delta": da,
            "cell_b_end": pb,
            "cell_b_next_start": nb,
            "cell_b_delta": db,
        }
        print(
            f"    {display_name}: "
            f"CellA end/start={_fmt(pa)}/{_fmt(na)} (delta={_fmt(da)}), "
            f"CellB end/start={_fmt(pb)}/{_fmt(nb)} (delta={_fmt(db)})"
        )
    return transition


def _avg_pair(v1: float | None, v2: float | None) -> float | None:
    vals = [v for v in (v1, v2) if isinstance(v, (int, float)) and math.isfinite(float(v))]
    if not vals:
        return None
    return float(sum(float(v) for v in vals) / len(vals))


def _build_full_cycle_export_row(full_cycle_index: int, snapshot: dict[str, Any]) -> dict[str, Any]:
    """Build requested cycle-by-cycle export row with unavailable reasons."""
    a_vars = snapshot.get("cell_a", {}).get("variables", {})
    b_vars = snapshot.get("cell_b", {}).get("variables", {})

    def _pack_value_and_reason(var: str) -> tuple[float | None, str | None]:
        a_payload = a_vars.get(var, {})
        b_payload = b_vars.get(var, {})
        a_val = a_payload.get("value")
        b_val = b_payload.get("value")
        a_reason = a_payload.get("unavailable_reason")
        b_reason = b_payload.get("unavailable_reason")

        # For continuity diagnostics, require both cells readable. If either cell is unavailable,
        # keep pack value as null and surface explicit reason.
        if a_val is None or b_val is None:
            reasons = []
            if a_val is None:
                reasons.append(f"CellA: {a_reason}")
            if b_val is None:
                reasons.append(f"CellB: {b_reason}")
            return None, "; ".join(reasons) if reasons else "Unavailable"

        if not math.isfinite(float(a_val)) or not math.isfinite(float(b_val)):
            return None, "Non-finite value"

        return _avg_pair(float(a_val), float(b_val)), None

    lli_val, lli_reason = _pack_value_and_reason("Loss of lithium inventory [%]")
    lam_ne_val, lam_ne_reason = _pack_value_and_reason("LAM_ne [%]")
    lam_pe_val, lam_pe_reason = _pack_value_and_reason("LAM_pe [%]")
    sei_val, sei_reason = _pack_value_and_reason("Loss of capacity to negative SEI [Ah]")
    r_val, r_reason = _pack_value_and_reason("Resistance [Ohm]")
    th_val, th_reason = _pack_value_and_reason("Throughput capacity [Ah]")

    return {
        "full_cycle": int(full_cycle_index),
        "lli_pct": lli_val,
        "lli_pct_unavailable_reason": lli_reason,
        "lam_ne_pct": lam_ne_val,
        "lam_ne_pct_unavailable_reason": lam_ne_reason,
        "lam_pe_pct": lam_pe_val,
        "lam_pe_pct_unavailable_reason": lam_pe_reason,
        "sei_capacity_loss_ah": sei_val,
        "sei_capacity_loss_ah_unavailable_reason": sei_reason,
        "resistance_ohm": r_val,
        "resistance_ohm_unavailable_reason": r_reason,
        "throughput_capacity_ah": th_val,
        "throughput_capacity_ah_unavailable_reason": th_reason,
    }


def _log_full_cycle_degradation_snapshot(full_cycle_index: int, parallel_pack: Any) -> None:
    """Log selected degradation variables at each full-cycle end."""
    if parallel_pack is None:
        return

    print(f"[Degradation FullCycle {full_cycle_index}] Snapshot")
    for cell_label, cell in (("Cell A", getattr(parallel_pack, "cell_a", None)), ("Cell B", getattr(parallel_pack, "cell_b", None))):
        print(f"  {cell_label}:")
        for display_name, variable_name in FULL_CYCLE_DEGRADATION_LOG_VARIABLES:
            value, reason = _safe_cell_solution_scalar_last(cell, variable_name)
            if value is None:
                print(f"    - {display_name}: N/A ({reason})")
            else:
                print(f"    - {display_name}: {value:.10g}")


@dataclass
class SimulationResult:
    """Container for traces and termination metadata."""

    time_trace: List[float] = field(default_factory=list)
    ia_trace: List[float] = field(default_factory=list)
    ib_trace: List[float] = field(default_factory=list)
    va_trace: List[float] = field(default_factory=list)
    vb_trace: List[float] = field(default_factory=list)
    soc_a_trace: List[float] = field(default_factory=list)
    soc_b_trace: List[float] = field(default_factory=list)
    cycle_index_trace: List[int] = field(default_factory=list)
    stop_reason: str = ""
    cycle_reasons: List[str] = field(default_factory=list)
    completed_cycles: int = 0
    full_cycle_count_requested: int = 0
    event_count_requested: int = 0
    event_count_executed: int = 0
    full_cycles_completed: int = 0
    cycle_summaries: List[dict[str, Any]] = field(default_factory=list)
    aging_summary: dict[str, Any] = field(default_factory=dict)
    aging_artifacts: dict[str, str] = field(default_factory=dict)
    full_cycle_degradation_rows: List[dict[str, Any]] = field(default_factory=list)
    full_cycle_transition_checks: List[dict[str, Any]] = field(default_factory=list)
    cycle_get_resistance_rows: List[dict[str, Any]] = field(default_factory=list)
    rest_intervals: List[dict[str, Any]] = field(default_factory=list)


@dataclass
class SimulationConfig:
    """Runtime simulation configuration for charge/discharge control limits."""

    charge_voltage_target_v: float = 4.15
    discharge_voltage_cutoff_v: float = 2.5
    cv_entry_v_per_cell: float | None = None
    safety_max_cell_v: float = 4.2
    cv_taper_current_threshold_a_fraction: float = 0.05
    cv_safety_timeout_s: float = 43200.0
    charge_cv_min_current_a: float = 0.01
    charge_cv_margin_v: float | None = None
    cv_entry_abs_tol_v: float = 1e-9
    rest_after_charge_s: float | None = None
    rest_after_discharge_s: float | None = None
    rest_between_events_s: float = 0.0

    def __post_init__(self) -> None:
        self.charge_voltage_target_v = float(self.charge_voltage_target_v)
        self.discharge_voltage_cutoff_v = float(self.discharge_voltage_cutoff_v)
        self.safety_max_cell_v = float(self.safety_max_cell_v)
        self.cv_taper_current_threshold_a_fraction = float(self.cv_taper_current_threshold_a_fraction)
        self.cv_safety_timeout_s = float(self.cv_safety_timeout_s)
        self.charge_cv_min_current_a = float(self.charge_cv_min_current_a)
        self.cv_entry_abs_tol_v = float(self.cv_entry_abs_tol_v)
        self.rest_between_events_s = max(0.0, float(self.rest_between_events_s))

        if self.rest_after_charge_s is None:
            self.rest_after_charge_s = self.rest_between_events_s
        else:
            self.rest_after_charge_s = max(0.0, float(self.rest_after_charge_s))

        if self.rest_after_discharge_s is None:
            self.rest_after_discharge_s = self.rest_between_events_s
        else:
            self.rest_after_discharge_s = max(0.0, float(self.rest_after_discharge_s))

        if self.cv_entry_v_per_cell is None:
            self.cv_entry_v_per_cell = self.charge_voltage_target_v
        else:
            self.cv_entry_v_per_cell = float(self.cv_entry_v_per_cell)

        if self.charge_cv_margin_v is None:
            self.charge_cv_margin_v = max(1e-6, self.safety_max_cell_v - self.charge_voltage_target_v)
        else:
            self.charge_cv_margin_v = max(1e-6, float(self.charge_cv_margin_v))


def _run_rest_interval(
    sim: Simulation,
    parallel_pack,
    current_source,
    dt: float,
    elapsed: float,
    result: SimulationResult,
    event_cycle_index: int,
    event_direction: str,
    rest_duration_s: float,
) -> tuple[float, dict[str, Any] | None]:
    """Run a zero-current rest interval between events and append traces/diagnostics."""
    if rest_duration_s <= 0.0:
        return elapsed, None

    original_current = float(current_source.current)
    rest_begin_time_s = float(elapsed)
    before_ia_a = float(parallel_pack.outputs[0])
    before_ib_a = float(parallel_pack.outputs[1])
    before_pack_a = before_ia_a + before_ib_a
    before_soc_a_pct = float(parallel_pack.outputs[2])
    before_soc_b_pct = float(parallel_pack.outputs[3])
    before_va_v = float(parallel_pack.cell_a.get_voltage())
    before_vb_v = float(parallel_pack.cell_b.get_voltage())
    before_dv_v = before_va_v - before_vb_v

    start_idx = len(result.time_trace)
    rest_steps = max(1, int(round(rest_duration_s / float(dt))))
    try:
        current_source.current = 0.0
        for _ in range(rest_steps):
            elapsed = _record_step(sim, parallel_pack, dt, elapsed, result, cycle_index=event_cycle_index)
    finally:
        current_source.current = original_current

    end_idx = len(result.time_trace) - 1
    if end_idx < start_idx:
        return elapsed, None

    ia_slice = result.ia_trace[start_idx : end_idx + 1]
    ib_slice = result.ib_trace[start_idx : end_idx + 1]
    va_slice = result.va_trace[start_idx : end_idx + 1]
    vb_slice = result.vb_trace[start_idx : end_idx + 1]

    after_ia_a = float(result.ia_trace[end_idx])
    after_ib_a = float(result.ib_trace[end_idx])
    after_pack_a = after_ia_a + after_ib_a
    after_soc_a_pct = float(result.soc_a_trace[end_idx])
    after_soc_b_pct = float(result.soc_b_trace[end_idx])
    after_va_v = float(result.va_trace[end_idx])
    after_vb_v = float(result.vb_trace[end_idx])
    after_dv_v = after_va_v - after_vb_v

    max_abs_pack_current_a = max(abs(float(a) + float(b)) for a, b in zip(ia_slice, ib_slice))
    max_abs_branch_current_a = max(max(abs(float(a)), abs(float(b))) for a, b in zip(ia_slice, ib_slice))
    max_abs_branch_sum_mismatch_a = max(abs(float(a) + float(b)) for a, b in zip(ia_slice, ib_slice))
    max_abs_voltage_delta_v = max(abs(float(a) - float(b)) for a, b in zip(va_slice, vb_slice))

    rest_diag = {
        "event_cycle_index": int(event_cycle_index),
        "event_direction": str(event_direction),
        "rest_begin_time_s": rest_begin_time_s,
        "rest_end_time_s": float(elapsed),
        "rest_duration_s_requested": float(rest_duration_s),
        "rest_duration_s_actual": float(elapsed - rest_begin_time_s),
        "rest_step_count": int(rest_steps),
        "external_pack_current_command_a": 0.0,
        "cell_a_current_before_rest_a": before_ia_a,
        "cell_b_current_before_rest_a": before_ib_a,
        "pack_current_before_rest_a": before_pack_a,
        "cell_a_current_after_rest_a": after_ia_a,
        "cell_b_current_after_rest_a": after_ib_a,
        "pack_current_after_rest_a": after_pack_a,
        "max_abs_branch_current_during_rest_a": max_abs_branch_current_a,
        "max_abs_pack_current_during_rest_a": max_abs_pack_current_a,
        "max_abs_branch_sum_mismatch_during_rest_a": max_abs_branch_sum_mismatch_a,
        "cell_a_voltage_before_rest_v": before_va_v,
        "cell_b_voltage_before_rest_v": before_vb_v,
        "cell_a_voltage_after_rest_v": after_va_v,
        "cell_b_voltage_after_rest_v": after_vb_v,
        "cell_voltage_delta_before_rest_v": before_dv_v,
        "cell_voltage_delta_after_rest_v": after_dv_v,
        "max_abs_cell_voltage_delta_during_rest_v": max_abs_voltage_delta_v,
        "cell_a_soc_before_rest_pct": before_soc_a_pct,
        "cell_b_soc_before_rest_pct": before_soc_b_pct,
        "cell_a_soc_after_rest_pct": after_soc_a_pct,
        "cell_b_soc_after_rest_pct": after_soc_b_pct,
        "soc_divergence_before_rest_pct": before_soc_a_pct - before_soc_b_pct,
        "soc_divergence_after_rest_pct": after_soc_a_pct - after_soc_b_pct,
    }

    return elapsed, rest_diag


def _capacity_from_soc_window(delta_soc_pct: float, throughput_ah: float) -> float | None:
    """Estimate full-capacity equivalent from throughput and SOC window."""
    soc_window_fraction = abs(delta_soc_pct) / 100.0
    if soc_window_fraction <= 1e-12:
        return None
    return throughput_ah / soc_window_fraction


def _build_cycle_summaries(
    result: SimulationResult,
    pack_current: float,
    alternate_charge_discharge: bool,
    nominal_capacity_a: float,
    nominal_capacity_b: float,
) -> list[dict[str, Any]]:
    """Build cycle-level FCC/SOH summary rows from recorded traces."""
    rows: list[dict[str, Any]] = []
    if not result.time_trace or not result.cycle_index_trace:
        return rows

    nominal_capacity_a = max(float(nominal_capacity_a), 1e-12)
    nominal_capacity_b = max(float(nominal_capacity_b), 1e-12)
    nominal_capacity_pack = nominal_capacity_a + nominal_capacity_b

    resistance_by_cycle: dict[int, dict[str, Any]] = {
        int(row.get("cycle_index")): row
        for row in result.cycle_get_resistance_rows
        if isinstance(row.get("cycle_index"), int)
    }

    def _safe_pct_change(initial: float | None, value: float | None) -> float | None:
        if initial is None or value is None:
            return None
        if abs(float(initial)) <= 1e-12:
            return None
        return (float(value) - float(initial)) / float(initial) * 100.0

    baseline_cycle = min(resistance_by_cycle) if resistance_by_cycle else None
    baseline_row = resistance_by_cycle.get(baseline_cycle) if baseline_cycle is not None else None
    base_a = baseline_row.get("cell_a_get_resistance_ohm") if baseline_row else None
    base_b = baseline_row.get("cell_b_get_resistance_ohm") if baseline_row else None
    base_pack = baseline_row.get("pack_get_resistance_ohm") if baseline_row else None
    base_eff_a = baseline_row.get("cell_a_get_effective_resistance_ohm") if baseline_row else None
    base_eff_b = baseline_row.get("cell_b_get_effective_resistance_ohm") if baseline_row else None
    base_eff_pack = baseline_row.get("pack_get_effective_resistance_ohm") if baseline_row else None

    max_cycle_num = max(int(x) for x in result.cycle_index_trace)
    for cycle_num in range(1, max_cycle_num + 1):
        indices = [i for i, c in enumerate(result.cycle_index_trace) if int(c) == cycle_num]
        if not indices:
            continue

        i_start = indices[0]
        i_end = indices[-1]

        start_soc_a = float(result.soc_a_trace[i_start])
        end_soc_a = float(result.soc_a_trace[i_end])
        start_soc_b = float(result.soc_b_trace[i_start])
        end_soc_b = float(result.soc_b_trace[i_end])

        delta_soc_a_pct = end_soc_a - start_soc_a
        delta_soc_b_pct = end_soc_b - start_soc_b

        throughput_a_ah = abs(delta_soc_a_pct) / 100.0 * nominal_capacity_a
        throughput_b_ah = abs(delta_soc_b_pct) / 100.0 * nominal_capacity_b
        throughput_pack_ah = throughput_a_ah + throughput_b_ah

        fcc_estimate_a_ah = _capacity_from_soc_window(delta_soc_a_pct, throughput_a_ah)
        fcc_estimate_b_ah = _capacity_from_soc_window(delta_soc_b_pct, throughput_b_ah)

        soc_window_pack_fraction = 0.0
        if nominal_capacity_pack > 0:
            soc_window_pack_fraction = (
                (abs(delta_soc_a_pct) / 100.0) * nominal_capacity_a
                + (abs(delta_soc_b_pct) / 100.0) * nominal_capacity_b
            ) / nominal_capacity_pack
        if soc_window_pack_fraction > 1e-12:
            fcc_estimate_pack_ah = throughput_pack_ah / soc_window_pack_fraction
        else:
            fcc_estimate_pack_ah = None

        soh_a_pct = None if fcc_estimate_a_ah is None else (fcc_estimate_a_ah / nominal_capacity_a) * 100.0
        soh_b_pct = None if fcc_estimate_b_ah is None else (fcc_estimate_b_ah / nominal_capacity_b) * 100.0
        soh_pack_pct = None
        if fcc_estimate_pack_ah is not None and nominal_capacity_pack > 0:
            soh_pack_pct = (fcc_estimate_pack_ah / nominal_capacity_pack) * 100.0

        signed_current = _current_for_cycle(pack_current, cycle_num - 1, alternate_charge_discharge)
        direction = "Discharge" if signed_current > 0.0 else "Charge"

        cycle_reason = ""
        if cycle_num - 1 < len(result.cycle_reasons):
            cycle_reason = result.cycle_reasons[cycle_num - 1]

        resistance_row = resistance_by_cycle.get(cycle_num, {})
        r_a = resistance_row.get("cell_a_get_resistance_ohm")
        r_b = resistance_row.get("cell_b_get_resistance_ohm")
        r_pack = resistance_row.get("pack_get_resistance_ohm")
        r_eff_a = resistance_row.get("cell_a_get_effective_resistance_ohm")
        r_eff_b = resistance_row.get("cell_b_get_effective_resistance_ohm")
        r_eff_pack = resistance_row.get("pack_get_effective_resistance_ohm")

        rows.append(
            {
                "cycle_index": cycle_num,
                "direction": direction,
                "time_start_s": float(result.time_trace[i_start]),
                "time_end_s": float(result.time_trace[i_end]),
                "duration_s": float(result.time_trace[i_end] - result.time_trace[i_start]),
                "start_soc_a_pct": start_soc_a,
                "end_soc_a_pct": end_soc_a,
                "delta_soc_a_pct": float(delta_soc_a_pct),
                "start_soc_b_pct": start_soc_b,
                "end_soc_b_pct": end_soc_b,
                "delta_soc_b_pct": float(delta_soc_b_pct),
                "throughput_a_ah": float(throughput_a_ah),
                "throughput_b_ah": float(throughput_b_ah),
                "throughput_pack_ah": float(throughput_pack_ah),
                "fcc_estimate_a_ah": fcc_estimate_a_ah,
                "fcc_estimate_b_ah": fcc_estimate_b_ah,
                "fcc_estimate_pack_ah": fcc_estimate_pack_ah,
                "fcc_estimate_source": "nominal_derived",
                "soh_a_pct": soh_a_pct,
                "soh_b_pct": soh_b_pct,
                "soh_pack_pct": soh_pack_pct,
                "soh_estimate_source": "nominal_derived",
                "end_va_v": float(result.va_trace[i_end]),
                "end_vb_v": float(result.vb_trace[i_end]),
                "termination_reason": cycle_reason,
                "cell_a_get_resistance_ohm": r_a,
                "cell_b_get_resistance_ohm": r_b,
                "pack_get_resistance_ohm": r_pack,
                "cell_a_get_resistance_change_pct": _safe_pct_change(base_a, r_a),
                "cell_b_get_resistance_change_pct": _safe_pct_change(base_b, r_b),
                "pack_get_resistance_change_pct": _safe_pct_change(base_pack, r_pack),
                "cell_a_get_effective_resistance_ohm": r_eff_a,
                "cell_b_get_effective_resistance_ohm": r_eff_b,
                "pack_get_effective_resistance_ohm": r_eff_pack,
                "cell_a_get_effective_resistance_change_pct": _safe_pct_change(base_eff_a, r_eff_a),
                "cell_b_get_effective_resistance_change_pct": _safe_pct_change(base_eff_b, r_eff_b),
                "pack_get_effective_resistance_change_pct": _safe_pct_change(base_eff_pack, r_eff_pack),
            }
        )

    return rows


def _build_cell_degradation_diagnostics(cell: Any) -> dict[str, Any]:
    extractor = getattr(cell, "extract_solution_variable_diagnostics", None)
    if not callable(extractor):
        reason = "Cell model does not expose DFN degradation diagnostics"
        variables = {
            name: {
                "initial": None,
                "final": None,
                "delta": None,
                "available": False,
                "unavailable_reason": reason,
            }
            for name in DEGRADATION_DIAGNOSTIC_VARIABLES
        }
    else:
        variables = extractor(DEGRADATION_DIAGNOSTIC_VARIABLES)

    available_names = [name for name, payload in variables.items() if payload.get("available")]
    unavailable = {
        name: payload.get("unavailable_reason")
        for name, payload in variables.items()
        if not payload.get("available")
    }
    return {
        "variables": variables,
        "available_count": len(available_names),
        "unavailable_count": len(unavailable),
        "available_variables": available_names,
        "unavailable_variables": unavailable,
    }


def _build_cell_keyword_variable_diagnostics(cell: Any) -> dict[str, Any]:
    """Build keyword-searched PyBaMM variable diagnostics from actual model variables."""
    search_terms = list(PYBAMM_DIAGNOSTIC_SEARCH_TERMS)
    extractor = getattr(cell, "search_solution_variable_diagnostics", None)
    if not callable(extractor):
        return {
            "search_terms": search_terms,
            "matched_variable_count": 0,
            "matched_variables": {},
            "available_count": 0,
            "unavailable_count": 0,
            "unavailable_reason": "Cell model does not expose keyword search diagnostics",
        }

    payload = extractor(search_terms)
    matched_variables = payload.get("matched_variables", {})
    available_count = sum(1 for p in matched_variables.values() if p.get("available"))
    unavailable_count = sum(1 for p in matched_variables.values() if not p.get("available"))
    payload["available_count"] = int(available_count)
    payload["unavailable_count"] = int(unavailable_count)
    return payload


def _resolve_resistance_growth_fields(cell_diag: dict[str, Any]) -> dict[str, Any]:
    variables = cell_diag.get("variables", {})
    preferred_sources = [
        "Resistance [Ohm]",
        "Local ECM resistance [Ohm]",
    ]
    for source_name in preferred_sources:
        payload = variables.get(source_name, {})
        if payload.get("available"):
            initial = payload.get("initial")
            final = payload.get("final")
            return {
                "initial_mohm": None if initial is None else float(initial) * 1000.0,
                "final_mohm": None if final is None else float(final) * 1000.0,
                "source_variable": source_name,
                "unavailable_reason": None,
            }

    reasons = []
    for source_name in preferred_sources:
        payload = variables.get(source_name, {})
        reason = payload.get("unavailable_reason")
        if reason:
            reasons.append(f"{source_name}: {reason}")
    return {
        "initial_mohm": None,
        "final_mohm": None,
        "source_variable": None,
        "unavailable_reason": "; ".join(reasons) if reasons else "No readable resistance variable available",
    }


def _build_aging_summary(cycle_rows: list[dict[str, Any]], parallel_pack: Any | None = None) -> dict[str, Any]:
    """Build aggregate FCC/SOH reporting metrics for aging-study observability."""
    if not cycle_rows:
        return {
            "cycle_count": 0,
            "fcc_tracking_available": False,
            "soh_tracking_available": False,
            "fcc_estimate_source": "nominal_derived",
            "soh_estimate_source": "nominal_derived",
            "physical_soh_tracking_available": False,
            "notes": "No cycle data recorded.",
        }

    def _series(key: str) -> list[float]:
        vals: list[float] = []
        for row in cycle_rows:
            v = row.get(key)
            if isinstance(v, (int, float)):
                vals.append(float(v))
        return vals

    fcc_pack = _series("fcc_estimate_pack_ah")
    soh_pack = _series("soh_pack_pct")

    cell_a_diag = _build_cell_degradation_diagnostics(getattr(parallel_pack, "cell_a", None)) if parallel_pack else {}
    cell_b_diag = _build_cell_degradation_diagnostics(getattr(parallel_pack, "cell_b", None)) if parallel_pack else {}
    cell_a_keyword_diag = (
        _build_cell_keyword_variable_diagnostics(getattr(parallel_pack, "cell_a", None)) if parallel_pack else {}
    )
    cell_b_keyword_diag = (
        _build_cell_keyword_variable_diagnostics(getattr(parallel_pack, "cell_b", None)) if parallel_pack else {}
    )
    cell_a_resistance = _resolve_resistance_growth_fields(cell_a_diag) if cell_a_diag else {}
    cell_b_resistance = _resolve_resistance_growth_fields(cell_b_diag) if cell_b_diag else {}

    def _consistency(vals: list[float]) -> dict[str, Any]:
        if not vals:
            return {"count": 0, "min": None, "max": None, "span": None, "mean": None}
        vmin = min(vals)
        vmax = max(vals)
        return {
            "count": len(vals),
            "min": vmin,
            "max": vmax,
            "span": vmax - vmin,
            "mean": sum(vals) / len(vals),
        }

    return {
        "cycle_count": len(cycle_rows),
        "fcc_tracking_available": bool(fcc_pack),
        "soh_tracking_available": bool(soh_pack),
        "fcc_estimate_source": "nominal_derived",
        "soh_estimate_source": "nominal_derived",
        "physical_soh_tracking_available": False,
        "physical_soh_note": "FCC/SOH fields remain nominal-derived placeholders and are not physical degradation SOH.",
        "resistance_variable_note": "Resistance [Ohm] is a PyBaMM model-derived diagnostic proxy and is not a validated experimental DCIR measurement.",
        "fcc_pack_stats": _consistency(fcc_pack),
        "soh_pack_stats": _consistency(soh_pack),
        "degradation_diagnostics": {
            "selected_variables": list(DEGRADATION_DIAGNOSTIC_VARIABLES),
            "cells": {
                "cell_a": cell_a_diag,
                "cell_b": cell_b_diag,
            },
        },
        "pybamm_variable_availability_report": {
            "search_terms": list(PYBAMM_DIAGNOSTIC_SEARCH_TERMS),
            "cells": {
                "cell_a": cell_a_keyword_diag,
                "cell_b": cell_b_keyword_diag,
            },
        },
        "cell_a_r_initial_mohm": cell_a_resistance.get("initial_mohm"),
        "cell_a_r_final_mohm": cell_a_resistance.get("final_mohm"),
        "cell_a_r_source_variable": cell_a_resistance.get("source_variable"),
        "cell_a_r_unavailable_reason": cell_a_resistance.get("unavailable_reason"),
        "cell_b_r_initial_mohm": cell_b_resistance.get("initial_mohm"),
        "cell_b_r_final_mohm": cell_b_resistance.get("final_mohm"),
        "cell_b_r_source_variable": cell_b_resistance.get("source_variable"),
        "cell_b_r_unavailable_reason": cell_b_resistance.get("unavailable_reason"),
        "reporting_columns": [
            "cycle_index",
            "direction",
            "throughput_pack_ah",
            "fcc_estimate_pack_ah",
            "fcc_estimate_source",
            "soh_pack_pct",
            "soh_estimate_source",
            "termination_reason",
        ],
    }


def _write_aging_artifacts(cycle_rows: list[dict[str, Any]], aging_summary: dict[str, Any]) -> dict[str, str]:
    """Write per-cycle FCC/SOH summary artifacts for aging-study reporting."""
    if not cycle_rows:
        return {}

    out_dir = Path("scripts/output") / f"aging_cycle_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    out_dir.mkdir(parents=True, exist_ok=True)

    csv_path = out_dir / "cycle_summary.csv"
    json_path = out_dir / "aging_summary.json"

    fieldnames = list(cycle_rows[0].keys())
    with csv_path.open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(cycle_rows)

    with json_path.open("w") as fp:
        json.dump({"aging_summary": aging_summary, "cycle_rows": cycle_rows}, fp, indent=2)

    return {
        "output_dir": str(out_dir),
        "cycle_summary_csv": str(csv_path),
        "aging_summary_json": str(json_path),
    }


def _write_full_cycle_degradation_csv(full_cycle_rows: list[dict[str, Any]], output_dir: str) -> str | None:
    """Write requested per-full-cycle degradation verification CSV."""
    if not full_cycle_rows:
        return None

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "full_cycle_degradation.csv"
    fieldnames = [
        "full_cycle",
        "lli_pct",
        "lam_ne_pct",
        "lam_pe_pct",
        "sei_capacity_loss_ah",
        "resistance_ohm",
        "throughput_capacity_ah",
    ]
    with csv_path.open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=fieldnames)
        writer.writeheader()
        for row in full_cycle_rows:
            writer.writerow({k: row.get(k) for k in fieldnames})
    return str(csv_path)


def _is_monotonic_with_tolerance(values: list[float], tol: float = 1e-12) -> tuple[bool, str]:
    if len(values) <= 1:
        return True, "constant"
    nondecreasing = all((values[i + 1] - values[i]) >= -tol for i in range(len(values) - 1))
    nonincreasing = all((values[i + 1] - values[i]) <= tol for i in range(len(values) - 1))
    if nondecreasing and nonincreasing:
        return True, "constant"
    if nondecreasing:
        return True, "nondecreasing"
    if nonincreasing:
        return True, "nonincreasing"
    return False, "nonmonotonic"


def _compute_trend_summary_and_deltas(full_cycle_rows: list[dict[str, Any]]) -> tuple[dict[str, Any], list[str], list[dict[str, Any]]]:
    """Compute degradation trend summary, warnings, and cycle-to-cycle delta rows."""
    variables = [
        "lli_pct",
        "lam_ne_pct",
        "lam_pe_pct",
        "sei_capacity_loss_ah",
        "resistance_ohm",
        "throughput_capacity_ah",
    ]
    if not full_cycle_rows:
        return {}, ["No full-cycle degradation rows available for trend sanity check."], []

    rows_sorted = sorted(full_cycle_rows, key=lambda r: int(r.get("full_cycle", 0)))
    trend_summary: dict[str, Any] = {}
    warnings: list[str] = []

    delta_rows: list[dict[str, Any]] = []
    for i in range(1, len(rows_sorted)):
        prev_row = rows_sorted[i - 1]
        curr_row = rows_sorted[i]
        delta_rows.append(
            {
                "full_cycle": int(curr_row.get("full_cycle", i + 1)),
                "delta_lli_pct": None if prev_row.get("lli_pct") is None or curr_row.get("lli_pct") is None else float(curr_row.get("lli_pct")) - float(prev_row.get("lli_pct")),
                "delta_lam_ne_pct": None if prev_row.get("lam_ne_pct") is None or curr_row.get("lam_ne_pct") is None else float(curr_row.get("lam_ne_pct")) - float(prev_row.get("lam_ne_pct")),
                "delta_lam_pe_pct": None if prev_row.get("lam_pe_pct") is None or curr_row.get("lam_pe_pct") is None else float(curr_row.get("lam_pe_pct")) - float(prev_row.get("lam_pe_pct")),
                "delta_sei_capacity_loss_ah": None if prev_row.get("sei_capacity_loss_ah") is None or curr_row.get("sei_capacity_loss_ah") is None else float(curr_row.get("sei_capacity_loss_ah")) - float(prev_row.get("sei_capacity_loss_ah")),
                "delta_resistance_ohm": None if prev_row.get("resistance_ohm") is None or curr_row.get("resistance_ohm") is None else float(curr_row.get("resistance_ohm")) - float(prev_row.get("resistance_ohm")),
                "delta_throughput_capacity_ah": None if prev_row.get("throughput_capacity_ah") is None or curr_row.get("throughput_capacity_ah") is None else float(curr_row.get("throughput_capacity_ah")) - float(prev_row.get("throughput_capacity_ah")),
            }
        )

    for var in variables:
        vals = [float(r[var]) for r in rows_sorted if isinstance(r.get(var), (int, float)) and math.isfinite(float(r.get(var)))]
        reason_key = f"{var}_unavailable_reason"
        unavailable_reasons = [r.get(reason_key) for r in rows_sorted if r.get(reason_key)]
        if not vals:
            trend_summary[var] = {
                "initial_value": None,
                "final_value": None,
                "absolute_delta": None,
                "percent_delta": None,
                "monotonic": None,
                "monotonic_direction": "unavailable",
                "max_cycle_to_cycle_delta": None,
                "min_cycle_to_cycle_delta": None,
                "unavailable_count": len(unavailable_reasons),
                "unavailable_reasons": unavailable_reasons,
            }
            continue

        initial = vals[0]
        final = vals[-1]
        abs_delta = final - initial
        pct_delta = None if abs(initial) <= 1e-12 else (abs_delta / initial) * 100.0
        deltas = [vals[i + 1] - vals[i] for i in range(len(vals) - 1)]
        monotonic, direction = _is_monotonic_with_tolerance(vals)
        trend_summary[var] = {
            "initial_value": initial,
            "final_value": final,
            "absolute_delta": abs_delta,
            "percent_delta": pct_delta,
            "monotonic": monotonic,
            "monotonic_direction": direction,
            "max_cycle_to_cycle_delta": max(deltas) if deltas else 0.0,
            "min_cycle_to_cycle_delta": min(deltas) if deltas else 0.0,
            "unavailable_count": len(unavailable_reasons),
            "unavailable_reasons": unavailable_reasons,
        }

    # Reset-like pattern: values repeatedly near initial value AND show jump/revert behavior.
    degradation_vars = ["lli_pct", "lam_ne_pct", "lam_pe_pct", "sei_capacity_loss_ah", "resistance_ohm"]
    for var in degradation_vars:
        vals = [float(r[var]) for r in rows_sorted if isinstance(r.get(var), (int, float)) and math.isfinite(float(r.get(var)))]
        unavailable_count = len([r for r in rows_sorted if r.get(f"{var}_unavailable_reason")])
        if unavailable_count > 0:
            warnings.append(
                f"{var} has {unavailable_count} unavailable extraction point(s); treat near-zero trend conclusions with caution."
            )
            continue
        if len(vals) < 3:
            continue
        initial = vals[0]
        tol = max(1e-12, abs(initial) * 1e-6)
        near_initial_hits = sum(1 for v in vals[1:] if abs(v - initial) <= tol)
        deltas = [vals[i + 1] - vals[i] for i in range(len(vals) - 1)]
        max_abs_delta = max(abs(d) for d in deltas) if deltas else 0.0
        # Require both: repeated near-initial hits and at least one meaningful jump.
        if near_initial_hits >= 2 and max_abs_delta > (tol * 100.0):
            warnings.append(
                f"{var} repeatedly returns near initial value (possible reset-like pattern): "
                f"{near_initial_hits} cycles within tol={tol:.3e}."
            )

    # Throughput should increase with full-cycle progression.
    throughput = trend_summary.get("throughput_capacity_ah", {})
    throughput_deltas = [row.get("delta_throughput_capacity_ah") for row in delta_rows if isinstance(row.get("delta_throughput_capacity_ah"), (int, float))]
    if throughput.get("initial_value") is not None and throughput.get("final_value") is not None:
        if float(throughput.get("final_value")) <= float(throughput.get("initial_value")):
            warnings.append("throughput_capacity_ah does not increase across full cycles.")
        elif any(float(d) <= 0.0 for d in throughput_deltas):
            warnings.append("throughput_capacity_ah has non-positive cycle-to-cycle delta(s).")

    # Resistance flat check.
    resistance = trend_summary.get("resistance_ohm", {})
    if resistance.get("initial_value") is not None and resistance.get("final_value") is not None:
        if int(resistance.get("unavailable_count", 0)) > 0:
            warnings.append("resistance_ohm trend includes unavailable extraction points.")
        else:
            r_vals = [float(r["resistance_ohm"]) for r in rows_sorted if isinstance(r.get("resistance_ohm"), (int, float))]
            if r_vals:
                r_span = max(r_vals) - min(r_vals)
                r_tol = max(1e-12, abs(r_vals[0]) * 1e-9)
                if r_span <= r_tol:
                    warnings.append("resistance_ohm is effectively flat across full cycles.")

    # Machine-precision-only changes on LLI/LAM/SEI set.
    eps_vars = ["lli_pct", "lam_ne_pct", "lam_pe_pct", "sei_capacity_loss_ah"]
    machine_precision_only = True
    for var in eps_vars:
        info = trend_summary.get(var, {})
        abs_delta = info.get("absolute_delta")
        if abs_delta is None:
            continue
        ref = info.get("initial_value")
        tol = max(1e-12, abs(ref) * 1e-12 if ref is not None else 1e-12)
        if abs(float(abs_delta)) > tol:
            machine_precision_only = False
            break
    if machine_precision_only:
        warnings.append(
            "LLI/LAM/SEI variables change only at machine-precision scale; this suggests weak aging signal or variable-selection limits."
        )

    return trend_summary, warnings, delta_rows


def _write_full_cycle_degradation_delta_csv(delta_rows: list[dict[str, Any]], output_dir: str) -> str | None:
    """Write cycle-to-cycle deltas for full-cycle degradation metrics."""
    if not delta_rows:
        return None

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "full_cycle_degradation_delta.csv"
    fieldnames = [
        "full_cycle",
        "delta_lli_pct",
        "delta_lam_ne_pct",
        "delta_lam_pe_pct",
        "delta_sei_capacity_loss_ah",
        "delta_resistance_ohm",
        "delta_throughput_capacity_ah",
    ]
    with csv_path.open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=fieldnames)
        writer.writeheader()
        for row in delta_rows:
            writer.writerow({k: row.get(k) for k in fieldnames})
    return str(csv_path)


def _record_step(
    sim: Simulation,
    pack_block,
    dt: float,
    elapsed: float,
    result: SimulationResult,
    cycle_index: int,
) -> float:
    """Advance one timestep and append outputs into trace arrays."""
    sim.timestep(dt=dt, adaptive=False)
    elapsed += dt

    ia = float(pack_block.outputs[0])
    ib = float(pack_block.outputs[1])
    va = float(pack_block.cell_a.get_voltage())
    vb = float(pack_block.cell_b.get_voltage())
    soc_a = float(pack_block.outputs[2])
    soc_b = float(pack_block.outputs[3])

    result.time_trace.append(elapsed)
    result.ia_trace.append(ia)
    result.ib_trace.append(ib)
    result.va_trace.append(va)
    result.vb_trace.append(vb)
    result.soc_a_trace.append(soc_a)
    result.soc_b_trace.append(soc_b)
    result.cycle_index_trace.append(int(cycle_index))

    return elapsed


def _capture_get_resistance_row(
    cycle_index: int,
    direction: str,
    parallel_pack: Any,
    pack_current: float,
) -> dict[str, Any]:
    """Capture runtime get_resistance() values used by current-sharing logic at cycle end."""

    def _safe_cell_r(cell: Any) -> tuple[float | None, str | None]:
        getter = getattr(cell, "get_resistance", None)
        if not callable(getter):
            return None, "get_resistance unavailable"
        try:
            value = float(getter())
        except Exception as exc:
            return None, f"read failed: {exc}"
        if not math.isfinite(value):
            return None, "non-finite value"
        return value, None

    def _safe_cell_reff(cell: Any, current: float) -> tuple[float | None, str | None]:
        getter = getattr(cell, "get_effective_resistance", None)
        if not callable(getter):
            return None, "get_effective_resistance unavailable"
        try:
            value = float(getter(current=float(current)))
        except Exception as exc:
            return None, f"read failed: {exc}"
        if not math.isfinite(value):
            return None, "non-finite value"
        return value, None

    cell_a = getattr(parallel_pack, "cell_a", None)
    cell_b = getattr(parallel_pack, "cell_b", None)
    r_a, r_a_reason = _safe_cell_r(cell_a)
    r_b, r_b_reason = _safe_cell_r(cell_b)
    r_eff_a, r_eff_a_reason = _safe_cell_reff(cell_a, pack_current)
    r_eff_b, r_eff_b_reason = _safe_cell_reff(cell_b, pack_current)

    if r_a is not None and r_b is not None:
        r_pack = 0.5 * (r_a + r_b)
        r_pack_reason = None
    else:
        r_pack = None
        reasons = []
        if r_a is None:
            reasons.append(f"cell_a: {r_a_reason}")
        if r_b is None:
            reasons.append(f"cell_b: {r_b_reason}")
        r_pack_reason = "; ".join(reasons) if reasons else "unavailable"

    if r_eff_a is not None and r_eff_b is not None:
        r_eff_pack = 0.5 * (r_eff_a + r_eff_b)
        r_eff_pack_reason = None
    else:
        r_eff_pack = None
        eff_reasons = []
        if r_eff_a is None:
            eff_reasons.append(f"cell_a: {r_eff_a_reason}")
        if r_eff_b is None:
            eff_reasons.append(f"cell_b: {r_eff_b_reason}")
        r_eff_pack_reason = "; ".join(eff_reasons) if eff_reasons else "unavailable"

    return {
        "cycle_index": int(cycle_index),
        "direction": str(direction),
        "cell_a_get_resistance_ohm": r_a,
        "cell_b_get_resistance_ohm": r_b,
        "pack_get_resistance_ohm": r_pack,
        "cell_a_get_effective_resistance_ohm": r_eff_a,
        "cell_b_get_effective_resistance_ohm": r_eff_b,
        "pack_get_effective_resistance_ohm": r_eff_pack,
        "cell_a_get_resistance_unavailable_reason": r_a_reason,
        "cell_b_get_resistance_unavailable_reason": r_b_reason,
        "pack_get_resistance_unavailable_reason": r_pack_reason,
        "cell_a_get_effective_resistance_unavailable_reason": r_eff_a_reason,
        "cell_b_get_effective_resistance_unavailable_reason": r_eff_b_reason,
        "pack_get_effective_resistance_unavailable_reason": r_eff_pack_reason,
    }


# ===== Charge/CV Control Defaults (legacy constants) =====
# Runtime behavior now uses SimulationConfig passed to run_simulation.
CHARGE_VOLTAGE_TARGET = 4.15
CV_ENTRY_V_PER_CELL = CHARGE_VOLTAGE_TARGET
SAFETY_MAX_CELL_V = 4.2
CV_TAPER_CURRENT_THRESHOLD_A_FRACTION = 0.05
CV_SAFETY_TIMEOUT_S = 43200.0
_CHARGE_CV_MIN_CURRENT_A = 0.01
_CHARGE_CV_PER_CELL_MARGIN_V = max(1e-6, SAFETY_MAX_CELL_V - CHARGE_VOLTAGE_TARGET)
_DISCHARGE_VOLTAGE_CUTOFF_V = 2.5
_CV_ENTRY_ABS_TOL_V = 1e-9


def _at_or_above_with_tolerance(value: float, threshold: float, abs_tol: float) -> bool:
    """Return True when value is at/above threshold, including near-equality float noise."""
    return value >= (threshold - abs_tol) or math.isclose(value, threshold, rel_tol=0.0, abs_tol=abs_tol)


def _calculate_power_cv_charge_current(
    va: float,
    vb: float,
    cc_current: float,
    charge_voltage_target_v: float,
    charge_cv_margin_v: float,
    charge_cv_min_current_a: float,
    gamma: float = 1.5,
) -> float:
    """Calculate CV charge current with power-law shaping near target."""
    v_avg = (va + vb) / 2.0
    voltage_error = charge_voltage_target_v - v_avg
    voltage_window = charge_cv_margin_v

    if voltage_window <= 0:
        return 0.0

    ratio = voltage_error / voltage_window
    if ratio <= 0.0:
        i_cv = 0.0
    else:
        i_cv = abs(cc_current) * (min(1.0, ratio) ** gamma)

    return max(i_cv, charge_cv_min_current_a)


def _calculate_quadratic_cv_charge_current(
    va: float,
    vb: float,
    cc_current: float,
    charge_voltage_target_v: float,
    charge_cv_margin_v: float,
    charge_cv_min_current_a: float,
) -> float:
    """Calculate CV charge current with quadratic shaping near target."""
    return _calculate_power_cv_charge_current(
        va,
        vb,
        cc_current,
        charge_voltage_target_v,
        charge_cv_margin_v,
        charge_cv_min_current_a,
        gamma=2.0,
    )


def _calculate_cv_charge_current(
    va: float,
    vb: float,
    cc_current: float,
    capacity_ah: float,
    charge_voltage_target_v: float,
    charge_cv_margin_v: float,
    charge_cv_min_current_a: float,
) -> float:
    """
    Calculate proportional CV charge current (pack-level control).
    
    Uses target-based linear control so current tapers as V_avg approaches target:
    I_cv = I_cc * ((V_target - V_avg) / V_margin), clamped to [0, I_cc]
    
    Returns minimum _CHARGE_CV_MIN_CURRENT_A to maintain charging phase.
    """
    v_avg = (va + vb) / 2.0
    voltage_error = charge_voltage_target_v - v_avg
    voltage_window = charge_cv_margin_v
    
    if voltage_window <= 0:
        return 0.0
    
    ratio = voltage_error / voltage_window
    if ratio <= 0.0:
        i_cv = 0.0
    else:
        i_cv = abs(cc_current) * min(1.0, ratio)
    
    # Clamp to minimum to prevent oscillation
    i_cv = max(i_cv, charge_cv_min_current_a)
    
    return i_cv


def _evaluate_linear_cccv_policy(
    policy_input: dict[str, Any],
    policy_params: dict[str, Any],
    policy_state: dict[str, Any],
) -> tuple[float, dict[str, Any], dict[str, Any]]:
    """Default linear CCCV policy evaluator."""
    _ = policy_params
    target = _calculate_cv_charge_current(
        policy_input["va"],
        policy_input["vb"],
        policy_input["i_cc_magnitude_a"],
        policy_input["capacity_ah"],
        policy_input["charge_voltage_target_v"],
        policy_input["cv_margin_v"],
        policy_input["min_charge_current_a"],
    )
    telemetry = {
        "policy_mode": "normal",
        "voltage_error_v": policy_input["charge_voltage_target_v"] - policy_input["v_avg"],
        "effective_gain_a_per_v": abs(policy_input["i_cc_magnitude_a"]) / max(1e-12, policy_input["cv_margin_v"]),
    }
    return target, policy_state, telemetry


def _evaluate_power_cccv_policy(
    policy_input: dict[str, Any],
    policy_params: dict[str, Any],
    policy_state: dict[str, Any],
) -> tuple[float, dict[str, Any], dict[str, Any]]:
    """Power-law CCCV policy evaluator."""
    gamma = float(policy_params.get("gamma", 1.5))
    target = _calculate_power_cv_charge_current(
        policy_input["va"],
        policy_input["vb"],
        policy_input["i_cc_magnitude_a"],
        policy_input["charge_voltage_target_v"],
        policy_input["cv_margin_v"],
        policy_input["min_charge_current_a"],
        gamma=gamma,
    )
    telemetry = {
        "policy_mode": "normal",
        "voltage_error_v": policy_input["charge_voltage_target_v"] - policy_input["v_avg"],
        "effective_gain_a_per_v": "nonlinear",
        "gamma": gamma,
    }
    return target, policy_state, telemetry


def _evaluate_quadratic_cccv_policy(
    policy_input: dict[str, Any],
    policy_params: dict[str, Any],
    policy_state: dict[str, Any],
) -> tuple[float, dict[str, Any], dict[str, Any]]:
    """Quadratic CCCV policy evaluator."""
    _ = policy_params
    target = _calculate_quadratic_cv_charge_current(
        policy_input["va"],
        policy_input["vb"],
        policy_input["i_cc_magnitude_a"],
        policy_input["charge_voltage_target_v"],
        policy_input["cv_margin_v"],
        policy_input["min_charge_current_a"],
    )
    telemetry = {
        "policy_mode": "normal",
        "voltage_error_v": policy_input["charge_voltage_target_v"] - policy_input["v_avg"],
        "effective_gain_a_per_v": "nonlinear",
    }
    return target, policy_state, telemetry


CHARGE_POLICY_REGISTRY: dict[str, dict[str, Any]] = {
    "linear_cccv": {
        "policy_id": "linear_cccv",
        "policy_version": "1.0.0",
        "policy_capabilities": {
            "supports_cc": True,
            "supports_cv": True,
            "supports_step_charge": False,
            "supports_discharge": False,
        },
        "required_signals": ["time_s", "dt_s", "va", "vb", "v_avg", "v_max", "i_pack"],
        "optional_signals": ["temperature_c", "plating_risk_score", "diffusion_estimator", "anode_potential_v"],
        "evaluator": _evaluate_linear_cccv_policy,
    },
    "power_cccv": {
        "policy_id": "power_cccv",
        "policy_version": "1.0.0",
        "policy_capabilities": {
            "supports_cc": True,
            "supports_cv": True,
            "supports_step_charge": False,
            "supports_discharge": False,
        },
        "required_signals": ["time_s", "dt_s", "va", "vb", "v_avg", "v_max", "i_pack"],
        "optional_signals": ["temperature_c", "plating_risk_score", "diffusion_estimator", "anode_potential_v"],
        "evaluator": _evaluate_power_cccv_policy,
    },
    "quadratic_cccv": {
        "policy_id": "quadratic_cccv",
        "policy_version": "1.0.0",
        "policy_capabilities": {
            "supports_cc": True,
            "supports_cv": True,
            "supports_step_charge": False,
            "supports_discharge": False,
        },
        "required_signals": ["time_s", "dt_s", "va", "vb", "v_avg", "v_max", "i_pack"],
        "optional_signals": ["temperature_c", "plating_risk_score", "diffusion_estimator", "anode_potential_v"],
        "evaluator": _evaluate_quadratic_cccv_policy,
    },
}


def _get_charge_policy_spec(policy_id: str) -> dict[str, Any]:
    """Resolve policy metadata and evaluator from registry."""
    if policy_id not in CHARGE_POLICY_REGISTRY:
        available = ", ".join(sorted(CHARGE_POLICY_REGISTRY.keys()))
        raise ValueError(f"Unknown charge policy '{policy_id}'. Available: {available}")
    return CHARGE_POLICY_REGISTRY[policy_id]


def _validate_policy_signals(policy_spec: dict[str, Any], available_signals: set[str]) -> tuple[list[str], list[str]]:
    """Return missing required/optional signals for a policy."""
    missing_required = [s for s in policy_spec["required_signals"] if s not in available_signals]
    missing_optional = [s for s in policy_spec["optional_signals"] if s not in available_signals]
    return missing_required, missing_optional


def _build_stage3_policy_input(
    elapsed: float,
    dt: float,
    cycle_idx: int,
    va: float,
    vb: float,
    ia: float,
    ib: float,
    v_avg: float,
    v_max: float,
    i_pack: float,
    cc_current_magnitude: float,
    capacity_ah: float,
    charge_voltage_target_v: float,
    safety_max_cell_v: float,
    cv_margin_v: float,
    min_charge_current_a: float,
) -> dict[str, Any]:
    """Build canonical Stage 3 policy input payload."""
    return {
        "time_s": elapsed,
        "dt_s": dt,
        "cycle_index": cycle_idx + 1,
        "va": va,
        "vb": vb,
        "v_avg": v_avg,
        "v_max": v_max,
        "ia": ia,
        "ib": ib,
        "i_pack": i_pack,
        "i_cc_magnitude_a": cc_current_magnitude,
        "capacity_ah": capacity_ah,
        "charge_voltage_target_v": charge_voltage_target_v,
        "safety_max_cell_v": safety_max_cell_v,
        "cv_margin_v": cv_margin_v,
        "min_charge_current_a": min_charge_current_a,
        "temperature_c": None,
        "plating_risk_score": None,
        "diffusion_estimator": None,
        "anode_potential_v": None,
    }


def _smooth_cv_command(
    target: float,
    cc_current: float,
    cv_state: dict,
    dt: float,
) -> tuple[float, dict]:
    """
    Smooth CV command to prevent bang-bang oscillation (Slice 2).
    
    Uses previous command memory to enforce smooth ramp transitions.
    Prevents sudden jumps between high and low currents.
    
    Aggressive asymmetric ramp limiting:
    - Ramp DOWN: No limit (follow target immediately when decreasing)
    - Ramp UP: 5% per second (prevents overshoot oscillation)
    
    Strategy: Allow current to drop rapidly when proportional law commands low,
    but prevent rapid rise to reduce oscillatory feedback.
    
    Args:
        target: Target command from proportional control law (A)
        cc_current: Full CC current magnitude (A)
        cv_state: State dict with 'prev_command' and 'is_initialized'
        dt: Time step (s)
    
    Returns:
        (command, updated_cv_state): Smoothed command and updated state
    """
    # Initialize on first call
    if not cv_state.get('is_initialized', False):
        cv_state['prev_command'] = target
        cv_state['is_initialized'] = True
        return target, cv_state
    
    # On subsequent calls: smooth the transition with asymmetric ramp
    prev = cv_state['prev_command']
    delta = target - prev
    
    if delta > 0:
        # Ramping UP: slow (5% per second) to prevent overshoot
        max_ramp_per_step = cc_current * 0.05 * (dt / 1.0)
        if abs(delta) <= max_ramp_per_step:
            command = target
        else:
            command = prev + max_ramp_per_step
    else:
        # Ramping DOWN: no limit, follow immediately for taper convergence
        command = target
    
    # Update state for next step
    cv_state['prev_command'] = command
    
    return command, cv_state


def _calculate_per_cell_cv_currents(
    va: float,
    vb: float,
    ia_nominal: float,
    ib_nominal: float,
    v_limit: float = CHARGE_VOLTAGE_TARGET,
    margin: float = _CHARGE_CV_PER_CELL_MARGIN_V,
    per_cell_state: dict = None,
) -> tuple[float, float, dict]:
    """
    Apply per-cell voltage limiting during CV charging.
    
    When a cell exceeds v_limit, reduce its current proportionally.
    Proportional feedback margin: _CHARGE_CV_PER_CELL_MARGIN_V (50mV)
    
    Args:
        va, vb: Cell A and B voltages (V)
        ia_nominal, ib_nominal: Nominal charging currents (A)
        v_limit: Per-cell voltage limit (V)
        per_cell_state: State dict (unused for Slice 2 - kept for compatibility)
    
    Returns:
        (ia_adjusted, ib_adjusted, per_cell_state): Adjusted currents and state
    """
    if per_cell_state is None:
        per_cell_state = {}
    
    ia_adjusted = ia_nominal
    ib_adjusted = ib_nominal
    
    # Per-cell feedback: reduce current if cell exceeds limit
    if va > v_limit:
        # Proportional reduction: reaches 0 current at (v_limit + margin)
        over_voltage = va - v_limit
        if margin > 0:
            reduction_factor = max(0.0, 1.0 - (over_voltage / margin))
        else:
            reduction_factor = 0.0 if over_voltage > 0 else 1.0
        ia_adjusted = ia_nominal * reduction_factor
    
    if vb > v_limit:
        # Same proportional reduction for Cell B
        over_voltage = vb - v_limit
        if margin > 0:
            reduction_factor = max(0.0, 1.0 - (over_voltage / margin))
        else:
            reduction_factor = 0.0 if over_voltage > 0 else 1.0
        ib_adjusted = ib_nominal * reduction_factor
    
    return ia_adjusted, ib_adjusted, per_cell_state


def _check_cv_termination(
    va: float,
    vb: float,
    ia: float,
    ib: float,
    cv_duration_elapsed: float,
    capacity_ah: float,
    v_target: float,
    cv_safety_timeout_s: float = CV_SAFETY_TIMEOUT_S,
    cv_taper_current_threshold_a_fraction: float = CV_TAPER_CURRENT_THRESHOLD_A_FRACTION,
) -> str:
    """
    Check CV charging termination conditions.

    Normal success termination:
    - V_avg >= V_target AND I_avg_abs <= taper_current_threshold

    Safety fallback:
    - cv_elapsed > CV_SAFETY_TIMEOUT_S (logged as cv_safety_timeout)

    Returns termination reason or empty string to continue.
    """
    v_avg = (va + vb) / 2.0
    i_avg_abs = abs((ia + ib) / 2.0)
    taper_current_threshold = cv_taper_current_threshold_a_fraction * capacity_ah
    
    # Voltage must reach target first
    if v_avg >= v_target and i_avg_abs <= taper_current_threshold:
        return (
            "cv_taper_current: "
            f"V_avg={v_avg:.3f}V >= {v_target:.2f}V "
            f"AND I_avg_abs={i_avg_abs:.4f}A <= {taper_current_threshold:.4f}A"
        )

    if cv_duration_elapsed > cv_safety_timeout_s:
        return (
            "cv_safety_timeout: "
            f"cv_elapsed={cv_duration_elapsed:.0f}s > {cv_safety_timeout_s:.0f}s "
            f"(V_avg={v_avg:.3f}V, I_avg_abs={i_avg_abs:.4f}A)"
        )
    
    return ""


def _cycle_end_reason(
    is_discharge: bool,
    soc_a: float,
    soc_b: float,
    soc_lower_bound: float,
    soc_upper_bound: float,
    va: float = float("nan"),
    vb: float = float("nan"),
    discharge_voltage_only: bool = False,
    charge_voltage_only: bool = False,
    discharge_voltage_cutoff_v: float = _DISCHARGE_VOLTAGE_CUTOFF_V,
) -> str:
    """Return cycle end reason, or empty string when cycle should continue."""
    import math
    if is_discharge:
        if not math.isnan(va) and not math.isnan(vb):
            if va <= discharge_voltage_cutoff_v or vb <= discharge_voltage_cutoff_v:
                return f"Discharge end: at least one cell reached voltage cutoff ({discharge_voltage_cutoff_v:.2f} V)"
        if (not discharge_voltage_only) and (soc_a <= soc_lower_bound or soc_b <= soc_lower_bound):
            return f"Discharge end: at least one cell reached lower SOC bound ({soc_lower_bound:.1f}%)"
    if not is_discharge:
        if (not charge_voltage_only) and (soc_a >= soc_upper_bound or soc_b >= soc_upper_bound):
            return f"Charge end: at least one cell reached upper SOC bound ({soc_upper_bound:.1f}%)"
    return ""


def _get_current_soc(pack_block) -> tuple[float, float]:
    """Read latest SOC values from block outputs."""
    soc_a = float(pack_block.outputs[2])
    soc_b = float(pack_block.outputs[3])
    return soc_a, soc_b


def _current_for_cycle(base_current: float, cycle_idx: int, alternate: bool) -> float:
    """Generate signed pack current for each cycle."""
    if not alternate:
        return float(base_current)
    if cycle_idx % 2 == 0:
        return float(base_current)
    return -float(base_current)


def _print_cycle_debug(cycle_idx: int, phase: str, soc_a: float, soc_b: float, direction: str) -> None:
    """Print cycle boundary SOC to verify state continuity across cycles."""
    print(
        f"[Cycle {cycle_idx + 1} {direction}] {phase}: "
        f"SOC_A={soc_a:.3f}%, SOC_B={soc_b:.3f}%"
    )


def run_simulation(
    blocks,
    connections,
    current_source,
    parallel_pack,
    dt: float,
    simulation_mode: str,
    sim_duration: float | None,
    max_cycle_time: float | None,
    pack_current: float,
    cycle_count: int = 1,
    alternate_charge_discharge: bool = False,
    soc_lower_bound: float = 0.0,
    soc_upper_bound: float = 100.0,
    charge_policy_id: str = "linear_cccv",
    charge_policy_params: dict[str, Any] | None = None,
    discharge_voltage_only: bool = False,
    charge_voltage_only: bool = False,
    sim_config: SimulationConfig | None = None,
) -> SimulationResult:
    """
    Execute pack simulation for fixed-time or cycle mode.

        Supports:
        - charge/discharge full-cycle termination
        - multiple event loop with alternating charge/discharge
        - termination conditions per event

        Semantics:
        - alternate_charge_discharge=False: cycle_count is event count
        - alternate_charge_discharge=True: cycle_count is full-cycle count,
            executed internally as 2 * cycle_count events
    """
    result = SimulationResult()
    runtime_config = SimulationConfig() if sim_config is None else sim_config

    sim = Simulation(blocks, connections=connections, dt=dt)
    sim.reset(0.0)

    elapsed = 0.0

    if simulation_mode == "Fixed Time Mode":
        if sim_duration is None:
            raise ValueError("Fixed Time Mode requires sim_duration.")
        n_steps = int(float(sim_duration) / float(dt))
        for _ in range(n_steps):
            elapsed = _record_step(sim, parallel_pack, dt, elapsed, result, cycle_index=1)
        result.stop_reason = "Fixed duration reached"
        result.completed_cycles = 1
        result.full_cycle_count_requested = 0
        result.event_count_requested = 0
        result.event_count_executed = 0
        result.full_cycles_completed = 0
        result.cycle_summaries = _build_cycle_summaries(
            result,
            pack_current=pack_current,
            alternate_charge_discharge=alternate_charge_discharge,
            nominal_capacity_a=parallel_pack.cell_a.capacity_ah,
            nominal_capacity_b=parallel_pack.cell_b.capacity_ah,
        )
        result.aging_summary = _build_aging_summary(result.cycle_summaries, parallel_pack=parallel_pack)
        result.aging_artifacts = _write_aging_artifacts(result.cycle_summaries, result.aging_summary)
        return result

    if abs(float(pack_current)) < 1e-12:
        raise ValueError("Full Cycle Mode requires non-zero pack current.")
    if max_cycle_time is None:
        raise ValueError("Full Cycle Mode requires max_cycle_time.")

    soc_lower_bound = max(0.0, min(100.0, float(soc_lower_bound)))
    soc_upper_bound = max(0.0, min(100.0, float(soc_upper_bound)))
    if soc_lower_bound >= soc_upper_bound:
        raise ValueError("SOC bounds must satisfy lower < upper.")

    max_steps = int(float(max_cycle_time) / float(dt))
    full_cycle_count_requested = max(1, int(cycle_count))
    if alternate_charge_discharge:
        event_count_requested = full_cycle_count_requested * 2
    else:
        event_count_requested = full_cycle_count_requested

    result.full_cycle_count_requested = full_cycle_count_requested
    result.event_count_requested = event_count_requested
    charge_policy_params = {} if charge_policy_params is None else dict(charge_policy_params)
    policy_spec = _get_charge_policy_spec(charge_policy_id)
    available_signals = {
        "time_s", "dt_s", "cycle_index",
        "va", "vb", "v_avg", "v_max", "ia", "ib", "i_pack",
        "i_cc_magnitude_a", "capacity_ah", "charge_voltage_target_v",
        "safety_max_cell_v", "cv_margin_v", "min_charge_current_a",
    }
    missing_required, missing_optional = _validate_policy_signals(policy_spec, available_signals)
    if missing_required:
        raise ValueError(
            f"Charge policy '{charge_policy_id}' missing required signals: {missing_required}"
        )
    if missing_optional:
        print(
            f"[Stage3Policy] optional signals unavailable for '{charge_policy_id}': {missing_optional}"
        )
    print(
        f"[Stage3Policy] selected='{policy_spec['policy_id']}' "
        f"version={policy_spec['policy_version']}"
    )

    prev_full_cycle_end_snapshot: dict[str, Any] | None = None
    prev_full_cycle_index: int | None = None

    for cycle_idx in range(event_count_requested):
        cycle_current = _current_for_cycle(pack_current, cycle_idx, alternate_charge_discharge)
        current_source.current = float(cycle_current)
        is_discharge = cycle_current > 0.0
        direction = "Discharge" if is_discharge else "Charge"

        current_full_cycle_index = (cycle_idx // 2 + 1) if alternate_charge_discharge else (cycle_idx + 1)
        is_full_cycle_start_boundary = ((cycle_idx % 2) == 0) if alternate_charge_discharge else True
        if is_full_cycle_start_boundary and prev_full_cycle_end_snapshot is not None and prev_full_cycle_index is not None:
            start_snapshot = _capture_cycle_state_snapshot(parallel_pack)
            _log_cycle_state_block(f"Cycle {current_full_cycle_index} Start", start_snapshot)
            transition = _log_transition_delta(prev_full_cycle_end_snapshot, start_snapshot, prev_full_cycle_index)
            result.full_cycle_transition_checks.append(transition)

        # If a cycle starts exactly at the boundary, mark it complete and continue.
        start_soc_a, start_soc_b = _get_current_soc(parallel_pack)
        _print_cycle_debug(cycle_idx, "Cycle Start", start_soc_a, start_soc_b, direction)
        start_reason = _cycle_end_reason(
            is_discharge,
            start_soc_a,
            start_soc_b,
            soc_lower_bound,
            soc_upper_bound,
            discharge_voltage_only=discharge_voltage_only,
            charge_voltage_only=charge_voltage_only,
            discharge_voltage_cutoff_v=runtime_config.discharge_voltage_cutoff_v,
        )
        if start_reason:
            result.cycle_reasons.append(
                f"Cycle {cycle_idx + 1} ({direction}): start boundary reached ({start_reason})"
            )
            result.completed_cycles = cycle_idx + 1
            result.event_count_executed = result.completed_cycles
            result.full_cycles_completed = (
                result.completed_cycles // 2 if alternate_charge_discharge else result.completed_cycles
            )
            result.stop_reason = start_reason
            continue

        cycle_reason = ""
        
        # ===== CC/CV state tracking for charge cycles =====
        cv_mode_active = False
        cv_mode_duration = 0.0
        cc_current_magnitude = abs(cycle_current)
        cv_command_state = {}  # Slice 2: State for smooth CV command
        per_cell_state = {}  # Slice 2: State for per-cell limiting hysteresis
        policy_state: dict[str, Any] = {}
        
        for _ in range(max_steps):
            elapsed = _record_step(sim, parallel_pack, dt, elapsed, result, cycle_index=cycle_idx + 1)

            # ===== Stage 1: Read State =====
            # Gather all voltages, currents, SOC, and derived values
            soc_a = result.soc_a_trace[-1]
            soc_b = result.soc_b_trace[-1]
            va = result.va_trace[-1]
            vb = result.vb_trace[-1]
            ia = result.ia_trace[-1]
            ib = result.ib_trace[-1]
            v_avg = (va + vb) / 2.0
            v_max = max(va, vb)
            i_avg_abs = abs((ia + ib) / 2.0)
            i_pack = ia + ib

            # ===== Stage 2: Phase Evaluation =====
            # Determine CC/CV state and update CV latch
            if not is_discharge:  # Charge cycle only
                # CC->CV transition: target-based per-cell entry
                if cv_mode_active or _at_or_above_with_tolerance(
                    v_max,
                    runtime_config.cv_entry_v_per_cell,
                    runtime_config.cv_entry_abs_tol_v,
                ):
                    if not cv_mode_active:
                        cv_mode_active = True
                        cv_mode_duration = 0.0
                        print(
                            f"[Cycle {cycle_idx + 1}] CV entry t={elapsed:.1f}s "
                            f"V_avg={v_avg:.4f}V V_max={v_max:.4f}V "
                            f"I_pack={i_pack:.4f}A target={runtime_config.charge_voltage_target_v:.4f}V"
                        )
                    cv_mode_duration += dt
                else:
                    cv_mode_duration = 0.0

            # ===== Stage 3: Command Generation =====
            # Generate current command based on phase
            if not is_discharge:  # Charge cycle
                if cv_mode_active:
                    # CV mode: policy-driven target generation + existing smoothing chain
                    policy_input = _build_stage3_policy_input(
                        elapsed=elapsed,
                        dt=dt,
                        cycle_idx=cycle_idx,
                        va=va,
                        vb=vb,
                        ia=ia,
                        ib=ib,
                        v_avg=v_avg,
                        v_max=v_max,
                        i_pack=i_pack,
                        cc_current_magnitude=cc_current_magnitude,
                        capacity_ah=parallel_pack.cell_a.capacity_ah,
                        charge_voltage_target_v=runtime_config.charge_voltage_target_v,
                        safety_max_cell_v=runtime_config.safety_max_cell_v,
                        cv_margin_v=runtime_config.charge_cv_margin_v,
                        min_charge_current_a=runtime_config.charge_cv_min_current_a,
                    )
                    target, policy_state, _policy_telemetry = policy_spec["evaluator"](
                        policy_input,
                        charge_policy_params,
                        policy_state,
                    )
                    i_cv_pack, cv_command_state = _smooth_cv_command(target, cc_current_magnitude, cv_command_state, dt)
                    
                    # Calculate nominal per-cell currents using current divider
                    r_a = parallel_pack.cell_a.get_resistance()
                    r_b = parallel_pack.cell_b.get_resistance()
                    i_a_nominal = i_cv_pack * r_b / (r_a + r_b)
                    i_b_nominal = i_cv_pack * r_a / (r_a + r_b)
                    
                    # Apply per-cell feedback limiting
                    i_a_adjusted, i_b_adjusted, per_cell_state = _calculate_per_cell_cv_currents(
                        va,
                        vb,
                        i_a_nominal,
                        i_b_nominal,
                        runtime_config.charge_voltage_target_v,
                        runtime_config.charge_cv_margin_v,
                        per_cell_state,
                    )
                    
                    # Total pack current (sum of adjusted per-cell currents)
                    i_cv_adjusted = i_a_adjusted + i_b_adjusted
                    current_source.current = -i_cv_adjusted  # Negative for charging
                else:
                    # CC mode: constant current
                    current_source.current = float(cycle_current)

            # ===== Stage 4: Termination Candidate Evaluation =====
            # Check all termination conditions and build candidates
            cycle_reason = ""
            termination_logged = False
            
            # Candidate 1: Generic cycle boundary (discharge SOC/voltage, charge SOC)
            cycle_reason = _cycle_end_reason(
                is_discharge,
                soc_a,
                soc_b,
                soc_lower_bound,
                soc_upper_bound,
                va,
                vb,
                discharge_voltage_only=discharge_voltage_only,
                charge_voltage_only=charge_voltage_only,
                discharge_voltage_cutoff_v=runtime_config.discharge_voltage_cutoff_v,
            )
            
            # Candidate 2: CV taper termination (charge only, when in CV)
            if not is_discharge and cv_mode_active:
                cv_termination_reason = _check_cv_termination(
                    va,
                    vb,
                    ia,
                    ib,
                    cv_mode_duration,
                    parallel_pack.cell_a.capacity_ah,
                    runtime_config.charge_voltage_target_v,
                    runtime_config.cv_safety_timeout_s,
                    runtime_config.cv_taper_current_threshold_a_fraction,
                )
                if cv_termination_reason:
                    cycle_reason = cv_termination_reason
                    print(
                        f"[Cycle {cycle_idx + 1}] Charge termination t={elapsed:.1f}s "
                        f"reason={cv_termination_reason} "
                        f"I_cell_avg_abs={i_avg_abs:.4f}A I_pack={i_pack:.4f}A"
                    )
                    termination_logged = True

            # Candidate 3: Safety termination (charge only, any phase)
            if not is_discharge and v_max >= runtime_config.safety_max_cell_v:
                cycle_reason = (
                    "charge_safety_max_cell_v: "
                    f"V_max={v_max:.4f}V >= {runtime_config.safety_max_cell_v:.4f}V"
                )
                print(
                    f"[Cycle {cycle_idx + 1}] Charge termination t={elapsed:.1f}s "
                    f"reason={cycle_reason} I_pack={i_pack:.4f}A"
                )
                termination_logged = True

            # ===== Stage 5: Arbitration =====
            # Apply winning termination reason (already selected above via overwrite precedence)
            if cycle_reason and (not is_discharge) and (not termination_logged):
                print(
                    f"[Cycle {cycle_idx + 1}] Charge termination t={elapsed:.1f}s "
                    f"reason={cycle_reason} I_cell_avg_abs={i_avg_abs:.4f}A I_pack={i_pack:.4f}A"
                )
            
            # ===== Stage 6: Apply Result =====
            # Break cycle if termination reason exists, otherwise continue to next step
            if cycle_reason:
                break

        if not cycle_reason:
            cycle_reason = "Max cycle time reached"

        end_soc_a, end_soc_b = _get_current_soc(parallel_pack)
        _print_cycle_debug(cycle_idx, "Cycle End", end_soc_a, end_soc_b, direction)
        result.cycle_reasons.append(f"Cycle {cycle_idx + 1} ({direction}): {cycle_reason}")
        result.cycle_get_resistance_rows.append(
            _capture_get_resistance_row(cycle_idx + 1, direction, parallel_pack, pack_current=i_pack)
        )

        ended_event_count = cycle_idx + 1
        ended_full_cycle = ((ended_event_count % 2) == 0) if alternate_charge_discharge else True
        full_cycle_index_at_end = (ended_event_count // 2) if alternate_charge_discharge else ended_event_count
        end_snapshot = _capture_cycle_state_snapshot(parallel_pack) if ended_full_cycle else None

        if cycle_reason == "Max cycle time reached":
            result.completed_cycles = cycle_idx + 1
            result.event_count_executed = result.completed_cycles
            result.full_cycles_completed = (
                result.completed_cycles // 2 if alternate_charge_discharge else result.completed_cycles
            )
            result.stop_reason = cycle_reason
            if ended_full_cycle and end_snapshot is not None:
                _log_cycle_state_block(f"Cycle {full_cycle_index_at_end} End", end_snapshot)
                result.full_cycle_degradation_rows.append(
                    _build_full_cycle_export_row(full_cycle_index_at_end, end_snapshot)
                )
                prev_full_cycle_end_snapshot = end_snapshot
                prev_full_cycle_index = full_cycle_index_at_end
            break

        # B2 lifecycle transition: rebuild DFN simulations from final per-cell solutions.
        # This prevents reusing event-terminated solutions directly via step(...) in next event.
        has_next_event = cycle_idx < event_count_requested - 1
        if has_next_event:
            for cell_model in (parallel_pack.cell_a, parallel_pack.cell_b):
                if hasattr(cell_model, "reinitialize_from_final_solution"):
                    try:
                        cell_model.reinitialize_from_final_solution()
                    except Exception as exc:
                        print(f"[SimulationEngine] lifecycle transition warning: {exc}")

            rest_duration_s = (
                runtime_config.rest_after_discharge_s
                if is_discharge
                else runtime_config.rest_after_charge_s
            )
            if rest_duration_s > 0.0:
                elapsed, rest_diag = _run_rest_interval(
                    sim=sim,
                    parallel_pack=parallel_pack,
                    current_source=current_source,
                    dt=dt,
                    elapsed=elapsed,
                    result=result,
                    event_cycle_index=cycle_idx + 1,
                    event_direction=direction,
                    rest_duration_s=rest_duration_s,
                )
                if rest_diag is not None:
                    result.rest_intervals.append(rest_diag)

        result.completed_cycles = cycle_idx + 1
        result.event_count_executed = result.completed_cycles
        result.full_cycles_completed = (
            result.completed_cycles // 2 if alternate_charge_discharge else result.completed_cycles
        )
        result.stop_reason = cycle_reason

        if ended_full_cycle and end_snapshot is not None:
            _log_cycle_state_block(f"Cycle {full_cycle_index_at_end} End", end_snapshot)
            result.full_cycle_degradation_rows.append(
                _build_full_cycle_export_row(full_cycle_index_at_end, end_snapshot)
            )
            prev_full_cycle_end_snapshot = end_snapshot
            prev_full_cycle_index = full_cycle_index_at_end

    if event_count_requested > 1:
        if alternate_charge_discharge:
            result.stop_reason = (
                f"{result.full_cycles_completed}/{result.full_cycle_count_requested} full cycles completed "
                f"({result.event_count_executed}/{result.event_count_requested} events). "
                f"Last: {result.stop_reason}"
            )
        else:
            result.stop_reason = (
                f"{result.completed_cycles}/{event_count_requested} events completed. "
                f"Last: {result.stop_reason}"
            )

    result.cycle_summaries = _build_cycle_summaries(
        result,
        pack_current=pack_current,
        alternate_charge_discharge=alternate_charge_discharge,
        nominal_capacity_a=parallel_pack.cell_a.capacity_ah,
        nominal_capacity_b=parallel_pack.cell_b.capacity_ah,
    )
    result.aging_summary = _build_aging_summary(result.cycle_summaries, parallel_pack=parallel_pack)
    result.aging_summary["state_carry_over_transitions"] = list(result.full_cycle_transition_checks)
    result.aging_summary["full_cycle_degradation_trace"] = list(result.full_cycle_degradation_rows)
    trend_summary, trend_warnings, delta_rows = _compute_trend_summary_and_deltas(result.full_cycle_degradation_rows)
    result.aging_summary["degradation_trend_summary"] = trend_summary
    result.aging_summary["degradation_trend_warnings"] = trend_warnings
    result.aging_artifacts = _write_aging_artifacts(result.cycle_summaries, result.aging_summary)
    full_cycle_csv = _write_full_cycle_degradation_csv(
        result.full_cycle_degradation_rows,
        output_dir=result.aging_artifacts.get("output_dir", "scripts/output"),
    )
    if full_cycle_csv:
        result.aging_artifacts["full_cycle_degradation_csv"] = full_cycle_csv
    full_cycle_delta_csv = _write_full_cycle_degradation_delta_csv(
        delta_rows,
        output_dir=result.aging_artifacts.get("output_dir", "scripts/output"),
    )
    if full_cycle_delta_csv:
        result.aging_artifacts["full_cycle_degradation_delta_csv"] = full_cycle_delta_csv

    return result
