"""CCCV headroom experiment: 4.20 target with separated controller/model limits.

Compares:
- Case A (zero headroom): target=4.20, controller limit=4.20, PyBaMM cutoff=4.20
- Case B (separated):     target=4.20, controller limit=4.25, PyBaMM cutoff=4.30

Scope constraints:
- Reuse SequenceAPackBlock and PyBaMMCellModel integration path.
- No changes to Sequence A equations, wrapper API, or pack physics.
"""

from __future__ import annotations

import csv
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
from pathsim import Connection, Simulation
from pathsim.blocks import Constant

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pybamm_cell_model import PyBaMMCellModel
from sequence_a_pack_block import SequenceAPackBlock
from simulation_engine import (
    SimulationConfig,
    _at_or_above_with_tolerance,
    _build_stage3_policy_input,
    _calculate_per_cell_cv_currents,
    _check_cv_termination,
    _current_for_cycle,
    _cycle_end_reason,
    _get_charge_policy_spec,
    _smooth_cv_command,
)


@dataclass
class CaseSpec:
    case_name: str
    charge_voltage_target_v: float
    charge_voltage_limit_v: float
    pybamm_upper_cutoff_v: float
    safety_max_cell_v: float
    initial_soc_a_pct: float = 99.9
    initial_soc_b_pct: float = 99.9
    rc_a_ohm: float = 0.10
    rc_b_ohm: float = 0.10
    cell_a_capacity_ah: float = 3.0
    cell_b_capacity_ah: float = 2.7
    dt_s: float = 10.0
    pack_current_a: float = 5.7
    cycle_count_full: int = 2
    max_cycle_time_s: float = 12000.0
    soc_lower_bound: float = 0.0
    soc_upper_bound: float = 100.0
    cv_taper_current_threshold_a_fraction: float = 0.05
    cv_safety_timeout_s: float = 43200.0
    cv_entry_v_per_cell: float | None = None
    charge_policy_id: str = "linear_cccv"


@dataclass
class TraceRow:
    case_name: str
    step: int
    time_s: float
    cycle_index: int
    direction: str
    phase: str
    ia_a: float
    ib_a: float
    ipack_a: float
    va_v: float
    vb_v: float
    v_max_v: float
    v_avg_v: float
    soc_a_pct: float
    soc_b_pct: float
    voltage_gap_v: float
    kcl_residual_a: float
    kvl_residual_a_v: float
    kvl_residual_b_v: float
    wrapper_err: bool
    cv_mode_active: bool
    termination_reason: str


@dataclass
class EventSummary:
    cycle_index: int
    direction: str
    termination_reason: str
    end_time_s: float
    end_v_avg_v: float
    end_v_max_v: float
    end_soc_avg_pct: float
    end_i_avg_abs_a: float
    min_i_avg_abs_a: float
    cv_mode_seen: bool
    cv_steps: int


@dataclass
class CaseResult:
    case: CaseSpec
    trace: list[TraceRow] = field(default_factory=list)
    events: list[EventSummary] = field(default_factory=list)
    max_abs_kcl_a: float = 0.0
    max_abs_kvl_a_v: float = 0.0
    max_abs_kvl_b_v: float = 0.0
    wrapper_err_count: int = 0


def _build_pack(case: CaseSpec) -> tuple[Simulation, SequenceAPackBlock, Constant]:
    cell_a = PyBaMMCellModel(
        capacity_ah=case.cell_a_capacity_ah,
        initial_soc_pct=case.initial_soc_a_pct,
        parameter_set="Chen2020",
        parameter_overrides={"Upper voltage cut-off [V]": case.pybamm_upper_cutoff_v},
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=case.cell_b_capacity_ah,
        initial_soc_pct=case.initial_soc_b_pct,
        parameter_set="Chen2020",
        parameter_overrides={"Upper voltage cut-off [V]": case.pybamm_upper_cutoff_v},
    )
    pack_block = SequenceAPackBlock(cell_a, cell_b, rc_a_ohm=case.rc_a_ohm, rc_b_ohm=case.rc_b_ohm)
    current_source = Constant(0.0)
    sim = Simulation(
        blocks=[current_source, pack_block],
        connections=[Connection(current_source[0], pack_block[0])],
        dt=case.dt_s,
        log=False,
    )
    sim.reset(0.0)
    return sim, pack_block, current_source


def _run_case(case: CaseSpec) -> CaseResult:
    runtime_cfg = SimulationConfig(
        charge_voltage_target_v=case.charge_voltage_target_v,
        charge_voltage_limit_v=case.charge_voltage_limit_v,
        discharge_voltage_cutoff_v=3.0,
        discharge_voltage_limit_v=3.0,
        cv_entry_v_per_cell=case.cv_entry_v_per_cell,
        safety_max_cell_v=case.safety_max_cell_v,
        cv_taper_current_threshold_a_fraction=case.cv_taper_current_threshold_a_fraction,
        cv_safety_timeout_s=case.cv_safety_timeout_s,
    )

    sim, pack, current_source = _build_pack(case)
    result = CaseResult(case=case)

    event_count = int(case.cycle_count_full) * 2
    max_steps = int(case.max_cycle_time_s / case.dt_s)
    policy_spec = _get_charge_policy_spec(case.charge_policy_id)

    elapsed = 0.0
    global_step = 0

    for cycle_idx in range(event_count):
        cycle_current = _current_for_cycle(case.pack_current_a, cycle_idx, alternate=True)
        current_source.value = float(cycle_current)
        is_discharge = bool(cycle_current > 0.0)
        direction = "Discharge" if is_discharge else "Charge"

        start_soc_a = float(pack.outputs[2])
        start_soc_b = float(pack.outputs[3])
        start_reason = _cycle_end_reason(
            is_discharge=is_discharge,
            soc_a=start_soc_a,
            soc_b=start_soc_b,
            soc_lower_bound=case.soc_lower_bound,
            soc_upper_bound=case.soc_upper_bound,
            discharge_voltage_cutoff_v=runtime_cfg.discharge_voltage_limit_v,
            charge_voltage_limit_v=runtime_cfg.charge_voltage_limit_v,
        )
        if start_reason:
            result.events.append(
                EventSummary(
                    cycle_index=cycle_idx + 1,
                    direction=direction,
                    termination_reason=f"start_boundary: {start_reason}",
                    end_time_s=elapsed,
                    end_v_avg_v=float("nan"),
                    end_v_max_v=float("nan"),
                    end_soc_avg_pct=0.5 * (start_soc_a + start_soc_b),
                    end_i_avg_abs_a=0.0,
                    min_i_avg_abs_a=0.0,
                    cv_mode_seen=False,
                    cv_steps=0,
                )
            )
            continue

        cv_mode_active = False
        cv_mode_duration = 0.0
        cv_mode_seen = False
        cv_steps = 0
        cc_current_magnitude = abs(cycle_current)
        cv_command_state: dict[str, Any] = {}
        per_cell_state: dict[str, Any] = {}
        policy_state: dict[str, Any] = {}
        min_i_avg_abs_a = float("inf")

        cycle_reason = ""
        end_v_avg = float("nan")
        end_v_max = float("nan")
        end_soc_avg = float("nan")
        end_i_avg_abs = float("nan")

        for _ in range(max_steps):
            sim.timestep(dt=case.dt_s, adaptive=False)
            elapsed += case.dt_s
            global_step += 1

            ia = float(pack.outputs[0])
            ib = float(pack.outputs[1])
            va = float(pack.cell_a.get_voltage())
            vb = float(pack.cell_b.get_voltage())
            soc_a = float(pack.outputs[2])
            soc_b = float(pack.outputs[3])
            v_avg = 0.5 * (va + vb)
            v_max = max(va, vb)
            i_pack = ia + ib
            i_avg_abs = abs(0.5 * (ia + ib))
            min_i_avg_abs_a = min(min_i_avg_abs_a, i_avg_abs)

            kcl = float(pack.last_kcl_residual)
            kvl_a = float(pack.last_kvl_residual_a)
            kvl_b = float(pack.last_kvl_residual_b)
            wrapper_err = bool(pack.last_wrapper_err)
            result.max_abs_kcl_a = max(result.max_abs_kcl_a, abs(kcl))
            result.max_abs_kvl_a_v = max(result.max_abs_kvl_a_v, abs(kvl_a))
            result.max_abs_kvl_b_v = max(result.max_abs_kvl_b_v, abs(kvl_b))
            result.wrapper_err_count += int(wrapper_err)

            # Stage 2: CC -> CV latch
            if not is_discharge:
                if cv_mode_active or _at_or_above_with_tolerance(
                    v_max,
                    runtime_cfg.cv_entry_v_per_cell,
                    runtime_cfg.cv_entry_abs_tol_v,
                ):
                    cv_mode_active = True
                    cv_mode_duration += case.dt_s
                else:
                    cv_mode_duration = 0.0
                cv_mode_seen = cv_mode_seen or cv_mode_active
                cv_steps += int(cv_mode_active)

            # Stage 3: current command generation (same helpers as simulation_engine)
            if not is_discharge:
                if cv_mode_active:
                    policy_input = _build_stage3_policy_input(
                        elapsed=elapsed,
                        dt=case.dt_s,
                        cycle_idx=cycle_idx,
                        va=va,
                        vb=vb,
                        ia=ia,
                        ib=ib,
                        v_avg=v_avg,
                        v_max=v_max,
                        i_pack=i_pack,
                        cc_current_magnitude=cc_current_magnitude,
                        capacity_ah=pack.cell_a.capacity_ah,
                        charge_voltage_target_v=runtime_cfg.charge_voltage_target_v,
                        safety_max_cell_v=runtime_cfg.safety_max_cell_v,
                        cv_margin_v=runtime_cfg.charge_cv_margin_v,
                        min_charge_current_a=runtime_cfg.charge_cv_min_current_a,
                    )
                    target, policy_state, _ = policy_spec["evaluator"](
                        policy_input,
                        {},
                        policy_state,
                    )
                    i_cv_pack, cv_command_state = _smooth_cv_command(
                        target=target,
                        cc_current=cc_current_magnitude,
                        cv_state=cv_command_state,
                        dt=case.dt_s,
                    )

                    r_a = pack.cell_a.get_resistance()
                    r_b = pack.cell_b.get_resistance()
                    i_a_nominal = i_cv_pack * r_b / (r_a + r_b)
                    i_b_nominal = i_cv_pack * r_a / (r_a + r_b)
                    i_a_adj, i_b_adj, per_cell_state = _calculate_per_cell_cv_currents(
                        va=va,
                        vb=vb,
                        ia_nominal=i_a_nominal,
                        ib_nominal=i_b_nominal,
                        v_limit=runtime_cfg.charge_voltage_target_v,
                        margin=runtime_cfg.charge_cv_margin_v,
                        per_cell_state=per_cell_state,
                    )
                    current_source.value = -(i_a_adj + i_b_adj)
                else:
                    current_source.value = float(cycle_current)

            # Stage 4/5: termination arbitration
            cycle_reason = ""
            if wrapper_err:
                cycle_reason = "wrapper_error: Sequence A pack wrapper reported error"

            if not cycle_reason:
                cycle_reason = _cycle_end_reason(
                    is_discharge=is_discharge,
                    soc_a=soc_a,
                    soc_b=soc_b,
                    soc_lower_bound=case.soc_lower_bound,
                    soc_upper_bound=case.soc_upper_bound,
                    va=va,
                    vb=vb,
                    discharge_voltage_only=False,
                    charge_voltage_only=False,
                    discharge_voltage_cutoff_v=runtime_cfg.discharge_voltage_limit_v,
                    charge_voltage_limit_v=runtime_cfg.charge_voltage_limit_v,
                )

            if not is_discharge and cv_mode_active:
                cv_reason = _check_cv_termination(
                    va=va,
                    vb=vb,
                    ia=ia,
                    ib=ib,
                    cv_duration_elapsed=cv_mode_duration,
                    capacity_ah=pack.cell_a.capacity_ah,
                    v_target=runtime_cfg.charge_voltage_target_v,
                    cv_safety_timeout_s=runtime_cfg.cv_safety_timeout_s,
                    cv_taper_current_threshold_a_fraction=runtime_cfg.cv_taper_current_threshold_a_fraction,
                )
                if cv_reason:
                    cycle_reason = cv_reason

            if not is_discharge and v_max >= runtime_cfg.safety_max_cell_v:
                cycle_reason = (
                    "max_voltage_reached: charge_safety_max_cell_v: "
                    f"V_max={v_max:.4f}V >= {runtime_cfg.safety_max_cell_v:.4f}V"
                )

            phase = "discharge" if is_discharge else ("charge_cv" if cv_mode_active else "charge_cc")
            result.trace.append(
                TraceRow(
                    case_name=case.case_name,
                    step=global_step,
                    time_s=elapsed,
                    cycle_index=cycle_idx + 1,
                    direction=direction,
                    phase=phase,
                    ia_a=ia,
                    ib_a=ib,
                    ipack_a=i_pack,
                    va_v=va,
                    vb_v=vb,
                    v_max_v=v_max,
                    v_avg_v=v_avg,
                    soc_a_pct=soc_a,
                    soc_b_pct=soc_b,
                    voltage_gap_v=va - vb,
                    kcl_residual_a=kcl,
                    kvl_residual_a_v=kvl_a,
                    kvl_residual_b_v=kvl_b,
                    wrapper_err=wrapper_err,
                    cv_mode_active=cv_mode_active,
                    termination_reason=cycle_reason,
                )
            )

            if cycle_reason:
                end_v_avg = v_avg
                end_v_max = v_max
                end_soc_avg = 0.5 * (soc_a + soc_b)
                end_i_avg_abs = i_avg_abs
                break

        if not cycle_reason:
            cycle_reason = "time_limit: Max cycle time reached"

        if math.isinf(min_i_avg_abs_a):
            min_i_avg_abs_a = float("nan")

        result.events.append(
            EventSummary(
                cycle_index=cycle_idx + 1,
                direction=direction,
                termination_reason=cycle_reason,
                end_time_s=elapsed,
                end_v_avg_v=end_v_avg,
                end_v_max_v=end_v_max,
                end_soc_avg_pct=end_soc_avg,
                end_i_avg_abs_a=end_i_avg_abs,
                min_i_avg_abs_a=min_i_avg_abs_a,
                cv_mode_seen=cv_mode_seen,
                cv_steps=cv_steps,
            )
        )

        if cycle_idx < event_count - 1:
            for cell_model in (pack.cell_a, pack.cell_b):
                if hasattr(cell_model, "reinitialize_from_final_solution"):
                    try:
                        cell_model.reinitialize_from_final_solution()
                    except Exception as exc:
                        print(f"[CCCVHeadroom] lifecycle transition warning: {exc}")

    return result


def _write_trace(path: Path, results: list[CaseResult]) -> None:
    fields = [
        "case_name",
        "step",
        "time_s",
        "cycle_index",
        "direction",
        "phase",
        "ia_a",
        "ib_a",
        "ipack_a",
        "va_v",
        "vb_v",
        "v_max_v",
        "v_avg_v",
        "soc_a_pct",
        "soc_b_pct",
        "voltage_gap_v",
        "kcl_residual_a",
        "kvl_residual_a_v",
        "kvl_residual_b_v",
        "wrapper_err",
        "cv_mode_active",
        "termination_reason",
    ]
    with path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=fields)
        writer.writeheader()
        for case in results:
            for row in case.trace:
                writer.writerow(row.__dict__)


def _charge_events(case_result: CaseResult) -> list[EventSummary]:
    return [ev for ev in case_result.events if ev.direction == "Charge"]


def _termination_bucket(reason: str) -> str:
    text = reason.lower()
    if "cv_taper_current" in text:
        return "cv_taper_current"
    if "cv_safety_timeout" in text:
        return "cv_safety_timeout"
    if "max_voltage_reached" in text:
        return "max_voltage_reached"
    if "wrapper_error" in text:
        return "wrapper_error"
    if "time_limit" in text:
        return "time_limit"
    return "other"


def _summarize_terminations(events: list[EventSummary]) -> dict[str, int]:
    out: dict[str, int] = {}
    for ev in events:
        key = _termination_bucket(ev.termination_reason)
        out[key] = out.get(key, 0) + 1
    return out


def _max_voltage(case_result: CaseResult) -> float:
    if not case_result.trace:
        return float("nan")
    return max(row.v_max_v for row in case_result.trace)


def _charge_current_series(case_result: CaseResult) -> np.ndarray:
    vals = [abs(0.5 * row.ipack_a) for row in case_result.trace if row.direction == "Charge"]
    return np.array(vals, dtype=float)


def _charge_tail_min_current(case_result: CaseResult) -> float:
    arr = _charge_current_series(case_result)
    if arr.size == 0:
        return float("nan")
    return float(np.min(arr))


def _last_charge_soc(case_result: CaseResult) -> float:
    events = _charge_events(case_result)
    if not events:
        return float("nan")
    return float(events[-1].end_soc_avg_pct)


def _last_charge_vavg(case_result: CaseResult) -> float:
    events = _charge_events(case_result)
    if not events:
        return float("nan")
    return float(events[-1].end_v_avg_v)


def _charge_has_taper(case_result: CaseResult, cc_current_a: float) -> bool:
    arr = _charge_current_series(case_result)
    if arr.size < 3:
        return False
    # Taper evidence: current dips below 60% of CC half-pack average.
    threshold = 0.60 * abs(cc_current_a) / 2.0
    return bool(np.min(arr) < threshold)


def _plot_results(path: Path, results: list[CaseResult]) -> None:
    case_map = {r.case.case_name: r for r in results}
    a = case_map["case_a_zero_headroom"]
    b = case_map["case_b_separated_headroom"]

    def series(r: CaseResult) -> dict[str, np.ndarray]:
        return {
            "t": np.array([x.time_s for x in r.trace], dtype=float),
            "va": np.array([x.va_v for x in r.trace], dtype=float),
            "vb": np.array([x.vb_v for x in r.trace], dtype=float),
            "ia": np.array([x.ia_a for x in r.trace], dtype=float),
            "ib": np.array([x.ib_a for x in r.trace], dtype=float),
            "ip": np.array([x.ipack_a for x in r.trace], dtype=float),
            "soc_a": np.array([x.soc_a_pct for x in r.trace], dtype=float),
            "soc_b": np.array([x.soc_b_pct for x in r.trace], dtype=float),
            "gap": np.array([x.voltage_gap_v for x in r.trace], dtype=float),
        }

    sa = series(a)
    sb = series(b)

    fig, axes = plt.subplots(5, 1, figsize=(13, 16), sharex=False)

    ax = axes[0]
    ax.plot(sa["t"], sa["va"], label="Case A Va", color="tab:red")
    ax.plot(sa["t"], sa["vb"], label="Case A Vb", color="tab:red", linestyle="--", alpha=0.8)
    ax.plot(sb["t"], sb["va"], label="Case B Va", color="tab:blue")
    ax.plot(sb["t"], sb["vb"], label="Case B Vb", color="tab:blue", linestyle="--", alpha=0.8)
    ax.axhline(4.20, color="gray", linestyle=":", linewidth=1, label="4.20V")
    ax.axhline(4.25, color="black", linestyle=":", linewidth=1, label="4.25V")
    ax.axhline(4.30, color="tab:green", linestyle=":", linewidth=1, label="4.30V")
    ax.set_title("Va/Vb vs Time")
    ax.set_ylabel("Voltage [V]")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8, ncol=3)

    ax = axes[1]
    ax.plot(sa["t"], sa["ia"], label="Case A Ia", color="tab:red", linestyle="--")
    ax.plot(sa["t"], sa["ib"], label="Case A Ib", color="tab:red", linestyle=":")
    ax.plot(sa["t"], sa["ip"], label="Case A Ipack", color="tab:red")
    ax.plot(sb["t"], sb["ia"], label="Case B Ia", color="tab:blue", linestyle="--")
    ax.plot(sb["t"], sb["ib"], label="Case B Ib", color="tab:blue", linestyle=":")
    ax.plot(sb["t"], sb["ip"], label="Case B Ipack", color="tab:blue")
    ax.set_title("Ia/Ib/Ipack vs Time")
    ax.set_ylabel("Current [A]")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8, ncol=3)

    ax = axes[2]
    ax.plot(sa["t"], sa["soc_a"], label="Case A SOC_A", color="tab:red")
    ax.plot(sa["t"], sa["soc_b"], label="Case A SOC_B", color="tab:red", linestyle="--")
    ax.plot(sb["t"], sb["soc_a"], label="Case B SOC_A", color="tab:blue")
    ax.plot(sb["t"], sb["soc_b"], label="Case B SOC_B", color="tab:blue", linestyle="--")
    ax.set_title("SOC vs Time")
    ax.set_ylabel("SOC [%]")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8, ncol=2)

    ax = axes[3]
    ax.plot(sa["t"], sa["gap"], label="Case A", color="tab:red")
    ax.plot(sb["t"], sb["gap"], label="Case B", color="tab:blue")
    ax.axhline(0.0, color="black", linestyle=":", linewidth=1)
    ax.set_title("Voltage Gap (Va - Vb)")
    ax.set_ylabel("Voltage gap [V]")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

    ax = axes[4]
    labels = ["Case A", "Case B"]
    end_v = [_last_charge_vavg(a), _last_charge_vavg(b)]
    end_i = [_charge_tail_min_current(a), _charge_tail_min_current(b)]
    x = np.arange(2)
    width = 0.35
    ax.bar(x - width / 2, end_v, width, label="Last charge end Vavg [V]", color="tab:purple")
    ax.bar(x + width / 2, end_i, width, label="Last charge min Iavg abs [A]", color="tab:orange")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_title("Termination Summary")
    ax.grid(True, alpha=0.3, axis="y")
    ax.legend(fontsize=8)

    fig.suptitle("CCCV Headroom Experiment", fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.98])
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def _format_term_count(counts: dict[str, int]) -> str:
    if not counts:
        return "none"
    ordered = sorted(counts.items(), key=lambda kv: kv[0])
    return ", ".join(f"{k}={v}" for k, v in ordered)


def _write_report(path: Path, case_a: CaseResult, case_b: CaseResult, trace_path: Path, plot_path: Path) -> None:
    charge_a = _charge_events(case_a)
    charge_b = _charge_events(case_b)
    term_a = _summarize_terminations(charge_a)
    term_b = _summarize_terminations(charge_b)

    has_taper_a = _charge_has_taper(case_a, case_a.case.pack_current_a)
    has_taper_b = _charge_has_taper(case_b, case_b.case.pack_current_a)
    last_soc_a = _last_charge_soc(case_a)
    last_soc_b = _last_charge_soc(case_b)
    last_vavg_a = _last_charge_vavg(case_a)
    last_vavg_b = _last_charge_vavg(case_b)
    min_i_a = _charge_tail_min_current(case_a)
    min_i_b = _charge_tail_min_current(case_b)
    max_v_a = _max_voltage(case_a)
    max_v_b = _max_voltage(case_b)

    b_has_taper_reason = term_b.get("cv_taper_current", 0) > 0
    a_problematic = (term_a.get("max_voltage_reached", 0) > 0) or (term_a.get("cv_safety_timeout", 0) > 0)
    b_not_hard_stop = not any("max_voltage_reached: Charge end: at least one cell reached voltage limit (4.20" in ev.termination_reason for ev in charge_b)
    bounded_b = max_v_b < case_b.case.charge_voltage_limit_v and max_v_b < case_b.case.pybamm_upper_cutoff_v
    residual_ok = (
        case_a.max_abs_kcl_a < 1e-9
        and case_a.max_abs_kvl_a_v < 1e-9
        and case_a.max_abs_kvl_b_v < 1e-9
        and case_b.max_abs_kcl_a < 1e-9
        and case_b.max_abs_kvl_a_v < 1e-9
        and case_b.max_abs_kvl_b_v < 1e-9
    )
    no_wrapper_err = (case_a.wrapper_err_count == 0 and case_b.wrapper_err_count == 0)

    passed = bool(
        a_problematic
        and b_not_hard_stop
        and (b_has_taper_reason or has_taper_b)
        and residual_ok
        and no_wrapper_err
        and bounded_b
    )

    lines = [
        "# CCCV Headroom Experiment Report",
        "",
        "## Purpose",
        "Compare zero-headroom CCCV (target/limit/model-cutoff collapsed at 4.20V) against separated headroom CCCV to verify whether clean CV taper completion is restored without changing Sequence A coupling physics.",
        "",
        "## Prior Root-Cause Summary",
        "Recent behavior showed fragile charge completion when charge target, controller charge voltage limit, and PyBaMM upper voltage cutoff were all 4.20V. The likely issue was control/event surface collapse at one voltage boundary, not Sequence A network coupling.",
        "",
        "## Case A Configuration (Baseline / Zero Headroom)",
        f"- charge_voltage_target_v = {case_a.case.charge_voltage_target_v:.2f}",
        f"- charge_voltage_limit_v = {case_a.case.charge_voltage_limit_v:.2f}",
        f"- Upper voltage cut-off [V] = {case_a.case.pybamm_upper_cutoff_v:.2f}",
        "",
        "## Case B Configuration (Separated Headroom)",
        f"- charge_voltage_target_v = {case_b.case.charge_voltage_target_v:.2f}",
        f"- charge_voltage_limit_v = {case_b.case.charge_voltage_limit_v:.2f}",
        f"- Upper voltage cut-off [V] = {case_b.case.pybamm_upper_cutoff_v:.2f}",
        "",
        "## Termination Reason Comparison",
        f"- Case A (charge events): {_format_term_count(term_a)}",
        f"- Case B (charge events): {_format_term_count(term_b)}",
        "",
        "## CV / Taper Behavior Comparison",
        f"- Case A taper evidence (current reduction after target): {has_taper_a}",
        f"- Case B taper evidence (current reduction after target): {has_taper_b}",
        f"- Case B cv_taper_current termination observed: {b_has_taper_reason}",
        "",
        "## Final SOC Comparison",
        f"- Case A last charge end SOC(avg): {last_soc_a:.3f}%",
        f"- Case B last charge end SOC(avg): {last_soc_b:.3f}%",
        f"- Delta (B - A): {last_soc_b - last_soc_a:.3f}%",
        "",
        "## End Voltage Comparison",
        f"- Case A last charge end Vavg: {last_vavg_a:.6f}V",
        f"- Case B last charge end Vavg: {last_vavg_b:.6f}V",
        f"- Case A max cell voltage observed: {max_v_a:.6f}V",
        f"- Case B max cell voltage observed: {max_v_b:.6f}V",
        "",
        "## Final / Minimum Average Charge Current Comparison",
        f"- Case A minimum charge I_avg_abs: {min_i_a:.6f}A",
        f"- Case B minimum charge I_avg_abs: {min_i_b:.6f}A",
        "",
        "## KCL/KVL Residual Summary",
        f"- Case A max |KCL|: {case_a.max_abs_kcl_a:.3e} A",
        f"- Case A max |KVL_A|: {case_a.max_abs_kvl_a_v:.3e} V",
        f"- Case A max |KVL_B|: {case_a.max_abs_kvl_b_v:.3e} V",
        f"- Case B max |KCL|: {case_b.max_abs_kcl_a:.3e} A",
        f"- Case B max |KVL_A|: {case_b.max_abs_kvl_a_v:.3e} V",
        f"- Case B max |KVL_B|: {case_b.max_abs_kvl_b_v:.3e} V",
        f"- Residuals near machine precision in both cases: {residual_ok}",
        "",
        "## Wrapper Error Summary",
        f"- Case A wrapper_err count: {case_a.wrapper_err_count}",
        f"- Case B wrapper_err count: {case_b.wrapper_err_count}",
        f"- Any wrapper error observed: {not no_wrapper_err}",
        "",
        "## Key Questions",
        f"1. Case A still problematic (max_voltage_reached/cv_safety_timeout/inconsistent): {a_problematic}",
        f"2. Case B terminates by cv_taper_current: {b_has_taper_reason}",
        f"3. Case B shows real CV/taper region (non-CC rectangular segment): {has_taper_b}",
        f"4. Case B SOC exceeds early-termination behavior of Case A: {last_soc_b > last_soc_a}",
        f"5. KCL/KVL residuals near machine precision: {residual_ok}",
        f"6. Wrapper errors present: {not no_wrapper_err}",
        f"7. Case B avoids 4.2000V hard-stop while bounded below 4.25/4.30: {b_not_hard_stop and bounded_b}",
        "",
        "## PASS / FAIL Verdict",
        "PASS" if passed else "FAIL",
        "",
        "## Limitations",
        "This is a short 2-full-cycle experiment intended for control-surface diagnosis. It does not validate lifetime aging, abuse behavior, thermal safety, or production charge policy qualification.",
        "",
        "## Final Interpretation",
    ]

    if passed:
        lines.extend([
            "The issue is not Sequence A coupling or PyBaMM wrapper integration. The issue is the zero-headroom CCCV configuration where charge target, controller voltage limit, and PyBaMM upper cutoff collapse to the same 4.20V surface.",
        ])
    else:
        lines.extend([
            "Case B did not cleanly restore the intended CCCV completion behavior. Check whether upper cutoff override was applied, whether charge_voltage_limit_v propagation is active in the charge termination path, and whether any remaining guard is still clamped near 4.20V.",
        ])

    lines.extend([
        "",
        "## Artifacts",
        f"- Trace CSV: {trace_path.name}",
        f"- Plot PNG: {plot_path.name}",
    ])

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    trace_path = ROOT / "cccv_headroom_experiment_trace.csv"
    report_path = ROOT / "cccv_headroom_experiment_report.md"
    plot_path = ROOT / "cccv_headroom_experiment_plots.png"

    case_a = CaseSpec(
        case_name="case_a_zero_headroom",
        charge_voltage_target_v=4.20,
        charge_voltage_limit_v=4.20,
        pybamm_upper_cutoff_v=4.20,
        safety_max_cell_v=4.20,
        cv_entry_v_per_cell=4.20,
    )
    case_b = CaseSpec(
        case_name="case_b_separated_headroom",
        charge_voltage_target_v=4.20,
        charge_voltage_limit_v=4.25,
        pybamm_upper_cutoff_v=4.30,
        safety_max_cell_v=4.30,
        cv_entry_v_per_cell=4.20,
    )

    result_a = _run_case(case_a)
    result_b = _run_case(case_b)
    results = [result_a, result_b]

    _write_trace(trace_path, results)
    _write_report(report_path, result_a, result_b, trace_path, plot_path)
    try:
        _plot_results(plot_path, results)
    except Exception as exc:
        print(f"[CCCVHeadroom] plot generation skipped: {exc}")

    term_a = _format_term_count(_summarize_terminations(_charge_events(result_a)))
    term_b = _format_term_count(_summarize_terminations(_charge_events(result_b)))
    print(f"case_a_charge_termination={term_a}")
    print(f"case_b_charge_termination={term_b}")
    print(f"case_a_max_v={_max_voltage(result_a):.6f}")
    print(f"case_b_max_v={_max_voltage(result_b):.6f}")
    print(f"wrapper_err_total={result_a.wrapper_err_count + result_b.wrapper_err_count}")
    print(f"trace={trace_path}")
    print(f"report={report_path}")
    print(f"plot={plot_path}")


if __name__ == "__main__":
    main()
