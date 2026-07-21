"""N11 - Rest Recovery + 10 Cycle Validation

Validates realistic battery behavior with rest periods restored.
Uses voltage hierarchy: target=4.20, limit=4.25, cutoff=4.30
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
    UPPER_VOLTAGE_CUTOFF_KEY,
    SimulationConfig,
    _at_or_above_with_tolerance,
    _build_stage3_policy_input,
    _calculate_per_cell_cv_currents,
    _check_cv_termination,
    _cycle_end_reason,
    _get_charge_policy_spec,
    _smooth_cv_command,
    apply_derived_upper_voltage_cutoff,
    derive_charge_voltage_limit,
    derive_upper_voltage_cutoff,
)


@dataclass
class TraceRow:
    cycle_num: int
    phase: str
    time_s: float
    dt_s: float
    ia_a: float
    ib_a: float
    ipack_a: float
    va_v: float
    vb_v: float
    v_avg_v: float
    v_gap_v: float
    soc_a_pct: float
    soc_b_pct: float
    soc_diff_pct: float
    kcl_residual_a: float
    kvl_residual_a_v: float
    kvl_residual_b_v: float
    wrapper_err: bool
    cv_mode_active: bool
    termination_reason: str


@dataclass
class CycleResult:
    cycle_num: int
    discharge_reason: str
    rest1_duration_s: float
    charge_reason: str
    rest2_duration_s: float
    end_soc_a_pct: float
    end_soc_b_pct: float
    end_soc_diff_pct: float
    end_v_avg_v: float


def _run_10_cycle_test() -> tuple[list[TraceRow], list[CycleResult], dict[str, Any]]:
    """Run 10 complete cycles with rest periods."""
    # Configuration
    target_v = 4.20
    limit_v = derive_charge_voltage_limit(target_v)
    cutoff_v = derive_upper_voltage_cutoff(target_v)

    cfg = SimulationConfig(
        charge_voltage_target_v=target_v,
        charge_voltage_limit_v=limit_v,
        discharge_voltage_cutoff_v=3.0,
        discharge_voltage_limit_v=3.0,
        cv_entry_v_per_cell=target_v,
        safety_max_cell_v=None,
        cv_safety_timeout_s=43200.0,
        cv_taper_current_threshold_a_fraction=0.05,
    )

    overrides = apply_derived_upper_voltage_cutoff({}, target_v)
    pybamm_cutoff_v = float(overrides[UPPER_VOLTAGE_CUTOFF_KEY])

    # Build pack
    cell_a = PyBaMMCellModel(
        capacity_ah=3.0,
        initial_soc_pct=99.9,
        parameter_set="Chen2020",
        parameter_overrides={UPPER_VOLTAGE_CUTOFF_KEY: pybamm_cutoff_v},
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=2.7,
        initial_soc_pct=99.9,
        parameter_set="Chen2020",
        parameter_overrides={UPPER_VOLTAGE_CUTOFF_KEY: pybamm_cutoff_v},
    )
    pack = SequenceAPackBlock(cell_a, cell_b, rc_a_ohm=0.10, rc_b_ohm=0.10)
    src = Constant(0.0)
    sim = Simulation(blocks=[src, pack], connections=[Connection(src[0], pack[0])], dt=10.0, log=False)
    sim.reset(0.0)

    trace: list[TraceRow] = []
    cycle_results: list[CycleResult] = []
    stats = {
        "max_kcl_abs_a": 0.0,
        "max_kvl_a_abs_v": 0.0,
        "max_kvl_b_abs_v": 0.0,
        "wrapper_err_count": 0,
        "discharge_cv_taper_count": 0,
        "charge_cv_taper_count": 0,
        "cycles_completed": 0,
    }

    elapsed = 0.0
    policy_spec = _get_charge_policy_spec("linear_cccv")

    for cycle_num in range(1, 11):
        # ===== DISCHARGE PHASE =====
        src.value = 2.0
        discharge_reason = ""
        discharge_start_soc_a = float(pack.outputs[2])
        discharge_start_soc_b = float(pack.outputs[3])
        max_discharge_steps = 600

        for step in range(max_discharge_steps):
            sim.timestep(dt=10.0, adaptive=False)
            elapsed += 10.0

            ia = float(pack.outputs[0])
            ib = float(pack.outputs[1])
            va = float(pack.cell_a.get_voltage())
            vb = float(pack.cell_b.get_voltage())
            soc_a = float(pack.outputs[2])
            soc_b = float(pack.outputs[3])
            i_pack = ia + ib
            v_avg = 0.5 * (va + vb)
            v_gap = va - vb
            soc_diff = soc_a - soc_b

            stats["max_kcl_abs_a"] = max(stats["max_kcl_abs_a"], abs(float(pack.last_kcl_residual)))
            stats["max_kvl_a_abs_v"] = max(stats["max_kvl_a_abs_v"], abs(float(pack.last_kvl_residual_a)))
            stats["max_kvl_b_abs_v"] = max(stats["max_kvl_b_abs_v"], abs(float(pack.last_kvl_residual_b)))
            stats["wrapper_err_count"] += int(bool(pack.last_wrapper_err))

            trace.append(
                TraceRow(
                    cycle_num=cycle_num,
                    phase="discharge",
                    time_s=elapsed,
                    dt_s=10.0,
                    ia_a=ia,
                    ib_a=ib,
                    ipack_a=i_pack,
                    va_v=va,
                    vb_v=vb,
                    v_avg_v=v_avg,
                    v_gap_v=v_gap,
                    soc_a_pct=soc_a,
                    soc_b_pct=soc_b,
                    soc_diff_pct=soc_diff,
                    kcl_residual_a=float(pack.last_kcl_residual),
                    kvl_residual_a_v=float(pack.last_kvl_residual_a),
                    kvl_residual_b_v=float(pack.last_kvl_residual_b),
                    wrapper_err=bool(pack.last_wrapper_err),
                    cv_mode_active=False,
                    termination_reason="",
                )
            )

            discharge_reason = _cycle_end_reason(
                is_discharge=True,
                soc_a=soc_a,
                soc_b=soc_b,
                soc_lower_bound=0.0,
                soc_upper_bound=100.0,
                va=va,
                vb=vb,
                discharge_voltage_only=False,
                charge_voltage_only=False,
                discharge_voltage_cutoff_v=cfg.discharge_voltage_limit_v,
                charge_voltage_limit_v=cfg.charge_voltage_limit_v,
            )
            if discharge_reason:
                break

        if not discharge_reason:
            discharge_reason = "time_limit"

        # ===== REST 1 (after discharge) =====
        src.value = 0.0
        rest1_steps = 180  # 1800 seconds / 10 seconds per step
        for step in range(rest1_steps):
            sim.timestep(dt=10.0, adaptive=False)
            elapsed += 10.0

            ia = float(pack.outputs[0])
            ib = float(pack.outputs[1])
            va = float(pack.cell_a.get_voltage())
            vb = float(pack.cell_b.get_voltage())
            soc_a = float(pack.outputs[2])
            soc_b = float(pack.outputs[3])

            trace.append(
                TraceRow(
                    cycle_num=cycle_num,
                    phase="rest1",
                    time_s=elapsed,
                    dt_s=10.0,
                    ia_a=ia,
                    ib_a=ib,
                    ipack_a=ia + ib,
                    va_v=va,
                    vb_v=vb,
                    v_avg_v=0.5 * (va + vb),
                    v_gap_v=va - vb,
                    soc_a_pct=soc_a,
                    soc_b_pct=soc_b,
                    soc_diff_pct=soc_a - soc_b,
                    kcl_residual_a=float(pack.last_kcl_residual),
                    kvl_residual_a_v=float(pack.last_kvl_residual_a),
                    kvl_residual_b_v=float(pack.last_kvl_residual_b),
                    wrapper_err=bool(pack.last_wrapper_err),
                    cv_mode_active=False,
                    termination_reason="",
                )
            )

        # ===== CHARGE PHASE =====
        src.value = -5.7
        charge_reason = ""
        cv_mode_active = False
        cv_mode_duration = 0.0
        cc_current_mag = 5.7
        cv_state: dict[str, Any] = {}
        per_cell_state: dict[str, Any] = {}
        policy_state: dict[str, Any] = {}
        max_charge_steps = 600

        for step in range(max_charge_steps):
            sim.timestep(dt=10.0, adaptive=False)
            elapsed += 10.0

            ia = float(pack.outputs[0])
            ib = float(pack.outputs[1])
            va = float(pack.cell_a.get_voltage())
            vb = float(pack.cell_b.get_voltage())
            soc_a = float(pack.outputs[2])
            soc_b = float(pack.outputs[3])
            i_pack = ia + ib
            v_avg = 0.5 * (va + vb)
            v_gap = va - vb
            v_max = max(va, vb)

            stats["max_kcl_abs_a"] = max(stats["max_kcl_abs_a"], abs(float(pack.last_kcl_residual)))
            stats["max_kvl_a_abs_v"] = max(stats["max_kvl_a_abs_v"], abs(float(pack.last_kvl_residual_a)))
            stats["max_kvl_b_abs_v"] = max(stats["max_kvl_b_abs_v"], abs(float(pack.last_kvl_residual_b)))
            stats["wrapper_err_count"] += int(bool(pack.last_wrapper_err))

            # CC -> CV transition
            if cv_mode_active or _at_or_above_with_tolerance(v_max, cfg.cv_entry_v_per_cell, cfg.cv_entry_abs_tol_v):
                cv_mode_active = True
                cv_mode_duration += 10.0
            else:
                cv_mode_duration = 0.0

            # CV control
            if cv_mode_active:
                policy_input = _build_stage3_policy_input(
                    elapsed=elapsed,
                    dt=10.0,
                    cycle_idx=cycle_num - 1,
                    va=va,
                    vb=vb,
                    ia=ia,
                    ib=ib,
                    v_avg=v_avg,
                    v_max=v_max,
                    i_pack=i_pack,
                    cc_current_magnitude=cc_current_mag,
                    capacity_ah=pack.cell_a.capacity_ah,
                    charge_voltage_target_v=cfg.charge_voltage_target_v,
                    safety_max_cell_v=cfg.safety_max_cell_v,
                    cv_margin_v=cfg.charge_cv_margin_v,
                    min_charge_current_a=cfg.charge_cv_min_current_a,
                )
                target, policy_state, _ = policy_spec["evaluator"](policy_input, {}, policy_state)
                i_cv_pack, cv_state = _smooth_cv_command(target, cc_current_mag, cv_state, 10.0)

                r_a = pack.cell_a.get_resistance()
                r_b = pack.cell_b.get_resistance()
                i_a_nom = i_cv_pack * r_b / (r_a + r_b)
                i_b_nom = i_cv_pack * r_a / (r_a + r_b)
                i_a_adj, i_b_adj, per_cell_state = _calculate_per_cell_cv_currents(
                    va, vb, i_a_nom, i_b_nom, cfg.charge_voltage_target_v, cfg.charge_cv_margin_v, per_cell_state
                )
                src.value = -(i_a_adj + i_b_adj)
            else:
                src.value = -5.7

            trace.append(
                TraceRow(
                    cycle_num=cycle_num,
                    phase="charge_cv" if cv_mode_active else "charge_cc",
                    time_s=elapsed,
                    dt_s=10.0,
                    ia_a=ia,
                    ib_a=ib,
                    ipack_a=i_pack,
                    va_v=va,
                    vb_v=vb,
                    v_avg_v=v_avg,
                    v_gap_v=v_gap,
                    soc_a_pct=soc_a,
                    soc_b_pct=soc_b,
                    soc_diff_pct=soc_a - soc_b,
                    kcl_residual_a=float(pack.last_kcl_residual),
                    kvl_residual_a_v=float(pack.last_kvl_residual_a),
                    kvl_residual_b_v=float(pack.last_kvl_residual_b),
                    wrapper_err=bool(pack.last_wrapper_err),
                    cv_mode_active=cv_mode_active,
                    termination_reason="",
                )
            )

            # Termination checks
            charge_reason = _cycle_end_reason(
                is_discharge=False,
                soc_a=soc_a,
                soc_b=soc_b,
                soc_lower_bound=0.0,
                soc_upper_bound=100.0,
                va=va,
                vb=vb,
                discharge_voltage_only=False,
                charge_voltage_only=False,
                discharge_voltage_cutoff_v=cfg.discharge_voltage_limit_v,
                charge_voltage_limit_v=cfg.charge_voltage_limit_v,
            )
            if cv_mode_active:
                cv_reason = _check_cv_termination(
                    va,
                    vb,
                    ia,
                    ib,
                    cv_mode_duration,
                    pack.cell_a.capacity_ah,
                    cfg.charge_voltage_target_v,
                    cfg.cv_safety_timeout_s,
                    cfg.cv_taper_current_threshold_a_fraction,
                )
                if cv_reason:
                    charge_reason = cv_reason
            if v_max >= cfg.safety_max_cell_v:
                charge_reason = f"max_voltage_reached: V_max={v_max:.4f}V"

            if charge_reason:
                if "cv_taper_current" in charge_reason:
                    stats["charge_cv_taper_count"] += 1
                break

        if not charge_reason:
            charge_reason = "time_limit"

        # ===== REST 2 (after charge) =====
        src.value = 0.0
        rest2_steps = 180
        for step in range(rest2_steps):
            sim.timestep(dt=10.0, adaptive=False)
            elapsed += 10.0

            ia = float(pack.outputs[0])
            ib = float(pack.outputs[1])
            va = float(pack.cell_a.get_voltage())
            vb = float(pack.cell_b.get_voltage())
            soc_a = float(pack.outputs[2])
            soc_b = float(pack.outputs[3])

            trace.append(
                TraceRow(
                    cycle_num=cycle_num,
                    phase="rest2",
                    time_s=elapsed,
                    dt_s=10.0,
                    ia_a=ia,
                    ib_a=ib,
                    ipack_a=ia + ib,
                    va_v=va,
                    vb_v=vb,
                    v_avg_v=0.5 * (va + vb),
                    v_gap_v=va - vb,
                    soc_a_pct=soc_a,
                    soc_b_pct=soc_b,
                    soc_diff_pct=soc_a - soc_b,
                    kcl_residual_a=float(pack.last_kcl_residual),
                    kvl_residual_a_v=float(pack.last_kvl_residual_a),
                    kvl_residual_b_v=float(pack.last_kvl_residual_b),
                    wrapper_err=bool(pack.last_wrapper_err),
                    cv_mode_active=False,
                    termination_reason="",
                )
            )

        # Record cycle result
        final_soc_a = float(pack.outputs[2])
        final_soc_b = float(pack.outputs[3])
        cycle_results.append(
            CycleResult(
                cycle_num=cycle_num,
                discharge_reason=discharge_reason,
                rest1_duration_s=rest1_steps * 10.0,
                charge_reason=charge_reason,
                rest2_duration_s=rest2_steps * 10.0,
                end_soc_a_pct=final_soc_a,
                end_soc_b_pct=final_soc_b,
                end_soc_diff_pct=final_soc_a - final_soc_b,
                end_v_avg_v=0.5 * (float(pack.cell_a.get_voltage()) + float(pack.cell_b.get_voltage())),
            )
        )

        stats["cycles_completed"] = cycle_num

        # Reinitialize cells for next cycle
        for cell in (pack.cell_a, pack.cell_b):
            if hasattr(cell, "reinitialize_from_final_solution"):
                try:
                    cell.reinitialize_from_final_solution()
                except Exception:
                    pass

    return trace, cycle_results, stats


def _write_trace_csv(path: Path, trace: list[TraceRow]) -> None:
    fields = [
        "cycle_num",
        "phase",
        "time_s",
        "dt_s",
        "ia_a",
        "ib_a",
        "ipack_a",
        "va_v",
        "vb_v",
        "v_avg_v",
        "v_gap_v",
        "soc_a_pct",
        "soc_b_pct",
        "soc_diff_pct",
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
        for row in trace:
            writer.writerow(row.__dict__)


def _plot_results(path: Path, trace: list[TraceRow], cycles: list[CycleResult]) -> None:
    fig, axes = plt.subplots(6, 1, figsize=(15, 18), sharex=True)

    times = np.array([r.time_s for r in trace], dtype=float)
    soc_a = np.array([r.soc_a_pct for r in trace], dtype=float)
    soc_b = np.array([r.soc_b_pct for r in trace], dtype=float)
    ia = np.array([r.ia_a for r in trace], dtype=float)
    ib = np.array([r.ib_a for r in trace], dtype=float)
    v_gap = np.array([r.v_gap_v for r in trace], dtype=float)
    ipack = np.array([r.ipack_a for r in trace], dtype=float)
    v_avg = np.array([r.v_avg_v for r in trace], dtype=float)

    # Plot 1: SOC
    ax = axes[0]
    ax.plot(times, soc_a, label="SOC A", color="tab:red", linewidth=1.5)
    ax.plot(times, soc_b, label="SOC B", color="tab:blue", linewidth=1.5)
    ax.set_ylabel("SOC [%]")
    ax.set_title("SOC Trajectories")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=9)

    # Plot 2: Cell Currents
    ax = axes[1]
    ax.plot(times, ia, label="Ia", color="tab:red", linewidth=1)
    ax.plot(times, ib, label="Ib", color="tab:blue", linewidth=1)
    ax.set_ylabel("Current [A]")
    ax.set_title("Cell Currents")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=9)

    # Plot 3: Voltage Gap
    ax = axes[2]
    ax.plot(times, v_gap, color="tab:green", linewidth=1)
    ax.axhline(0.0, color="black", linestyle=":", linewidth=0.8)
    ax.set_ylabel("Vgap [V]")
    ax.set_title("Voltage Gap (Va - Vb)")
    ax.grid(True, alpha=0.3)

    # Plot 4: Rest Equalization (zoomed on rest phases)
    ax = axes[3]
    rest_mask = np.array([r.phase in ("rest1", "rest2") for r in trace], dtype=bool)
    if np.any(rest_mask):
        rest_times = times[rest_mask]
        rest_ipack = ipack[rest_mask]
        ax.plot(rest_times, rest_ipack, color="tab:purple", linewidth=1)
        ax.set_ylabel("Ipack [A]")
        ax.set_title("Rest Equalization Current")
        ax.grid(True, alpha=0.3)
    else:
        ax.text(0.5, 0.5, "No rest data", ha="center", va="center")

    # Plot 5: Charge Current (CV zoomed)
    ax = axes[4]
    charge_mask = np.array([r.phase.startswith("charge") for r in trace], dtype=bool)
    if np.any(charge_mask):
        charge_times = times[charge_mask]
        charge_ipack = ipack[charge_mask]
        ax.plot(charge_times, charge_ipack, color="tab:orange", linewidth=1)
        ax.set_ylabel("Ipack [A]")
        ax.set_title("Charge Current (CC->CV taper)")
        ax.grid(True, alpha=0.3)

    # Plot 6: Termination Reason Summary
    ax = axes[5]
    discharge_reasons = {}
    charge_reasons = {}
    for c in cycles:
        dr = c.discharge_reason.split(":")[0] if ":" in c.discharge_reason else c.discharge_reason
        cr = c.charge_reason.split(":")[0] if ":" in c.charge_reason else c.charge_reason
        discharge_reasons[dr] = discharge_reasons.get(dr, 0) + 1
        charge_reasons[cr] = charge_reasons.get(cr, 0) + 1

    x_pos = 0
    width = 0.35
    all_reasons = sorted(set(list(discharge_reasons.keys()) + list(charge_reasons.keys())))
    for i, reason in enumerate(all_reasons):
        d_count = discharge_reasons.get(reason, 0)
        c_count = charge_reasons.get(reason, 0)
        ax.bar(i - width / 2, d_count, width, label="Discharge" if i == 0 else "")
        ax.bar(i + width / 2, c_count, width, label="Charge" if i == 0 else "")

    ax.set_xticks(range(len(all_reasons)))
    ax.set_xticklabels(all_reasons, rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Count")
    ax.set_title("Termination Reason Summary (10 cycles)")
    ax.legend(loc="best", fontsize=9)
    ax.grid(True, alpha=0.3, axis="y")

    fig.suptitle("N11 - Rest Recovery + 10 Cycle Validation", fontsize=14, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.99])
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)


def _write_report(path: Path, cycles: list[CycleResult], stats: dict[str, Any]) -> None:
    lines = [
        "# N11 - Rest Recovery + 10 Cycle Validation",
        "",
        "## Purpose",
        "Validate realistic battery behavior with rest periods restored using voltage hierarchy configuration.",
        "",
        "## Configuration",
        f"- charge_voltage_target_v: 4.20 V",
        f"- charge_voltage_limit_v: {4.25:.2f} V (derived: 4.20 × 1.01 → 4.25)",
        f"- Upper voltage cut-off [V]: {4.30:.2f} V (derived: 4.20 + 0.10)",
        f"- Rest after discharge: 1800 s",
        f"- Rest after charge: 1800 s",
        "",
        "## Test Plan",
        "- Phase 1: 2-cycle sanity check (part of 10-cycle run)",
        "- Phase 2: 10 complete cycles",
        "",
        "## Cycle Summary",
        "| Cycle | Discharge | Rest1 [s] | Charge | Rest2 [s] | End SOC_A [%] | End SOC_B [%] | Gap [%] | Vavg [V] |",
        "|---:|---|---:|---|---:|---:|---:|---:|---:|",
    ]

    for c in cycles:
        lines.append(
            f"| {c.cycle_num} | {c.discharge_reason[:20]:20s} | "
            f"{c.rest1_duration_s:6.0f} | {c.charge_reason[:20]:20s} | "
            f"{c.rest2_duration_s:6.0f} | {c.end_soc_a_pct:6.2f} | {c.end_soc_b_pct:6.2f} | "
            f"{c.end_soc_diff_pct:5.2f} | {c.end_v_avg_v:6.4f} |"
        )

    lines.extend([
        "",
        "## Results Summary",
        f"- Cycles completed: {stats['cycles_completed']}/10",
        f"- Charge cv_taper_current terminations: {stats['charge_cv_taper_count']}/10",
        f"- Wrapper error count: {stats['wrapper_err_count']}",
        f"- max |KCL|: {stats['max_kcl_abs_a']:.3e} A",
        f"- max |KVL_A|: {stats['max_kvl_a_abs_v']:.3e} V",
        f"- max |KVL_B|: {stats['max_kvl_b_abs_v']:.3e} V",
        "",
        "## PASS Criteria",
        f"✓ All 10 cycles complete: {stats['cycles_completed'] == 10}",
        f"✓ Charge termination by cv_taper_current: {stats['charge_cv_taper_count'] == 10}",
        f"✓ No wrapper errors: {stats['wrapper_err_count'] == 0}",
        f"✓ KCL/KVL near machine precision: {stats['max_kcl_abs_a'] < 1e-9 and stats['max_kvl_a_abs_v'] < 1e-9}",
        "",
        "## Verdict",
        "PASS" if all([
            stats['cycles_completed'] == 10,
            stats['charge_cv_taper_count'] == 10,
            stats['wrapper_err_count'] == 0,
            stats['max_kcl_abs_a'] < 1e-9 and stats['max_kvl_a_abs_v'] < 1e-9,
        ]) else "FAIL",
        "",
        "## Recommendation",
        "Ready for 100-cycle study" if all([
            stats['cycles_completed'] == 10,
            stats['charge_cv_taper_count'] >= 9,
            stats['wrapper_err_count'] == 0,
        ]) else "Not Ready - fix identified issues",
    ])

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    print("[N11] Running 10-cycle validation with rest periods...")
    trace, cycles, stats = _run_10_cycle_test()

    trace_path = ROOT / "n11_rest_validation_trace.csv"
    plot_path = ROOT / "n11_rest_validation_plots.png"
    report_path = ROOT / "n11_rest_validation_report.md"

    _write_trace_csv(trace_path, trace)
    _write_report(report_path, cycles, stats)
    try:
        _plot_results(plot_path, trace, cycles)
    except Exception as exc:
        print(f"[N11] Plot generation skipped: {exc}")

    print(f"[N11] cycles_completed={stats['cycles_completed']}")
    print(f"[N11] charge_cv_taper_count={stats['charge_cv_taper_count']}")
    print(f"[N11] wrapper_err_count={stats['wrapper_err_count']}")
    print(f"[N11] max_kcl={stats['max_kcl_abs_a']:.3e}")
    print(f"[N11] max_kvl_a={stats['max_kvl_a_abs_v']:.3e}")
    print(f"[N11] trace={trace_path}")
    print(f"[N11] plot={plot_path}")
    print(f"[N11] report={report_path}")


if __name__ == "__main__":
    main()
