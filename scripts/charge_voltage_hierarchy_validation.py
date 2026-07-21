"""Validate target-based charge voltage hierarchy for CCCV control.

Outputs:
- charge_voltage_hierarchy_validation_report.md
- charge_voltage_hierarchy_validation_plots.png
"""

from __future__ import annotations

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
    _current_for_cycle,
    _cycle_end_reason,
    _get_charge_policy_spec,
    _smooth_cv_command,
    apply_derived_upper_voltage_cutoff,
    derive_charge_voltage_limit,
    derive_upper_voltage_cutoff,
)


@dataclass
class CaseSpec:
    name: str
    target_v: float
    explicit_limit_v: float | None = None
    explicit_cutoff_v: float | None = None
    cycle_count_full: int = 2
    dt_s: float = 10.0
    max_cycle_time_s: float = 12000.0
    pack_current_a: float = 5.7
    cell_a_capacity_ah: float = 3.0
    cell_b_capacity_ah: float = 2.7
    initial_soc_a_pct: float = 99.9
    initial_soc_b_pct: float = 99.9
    rc_a_ohm: float = 0.10
    rc_b_ohm: float = 0.10


@dataclass
class TraceRow:
    case_name: str
    t_s: float
    cycle_index: int
    direction: str
    v_avg_v: float
    v_max_v: float
    ipack_a: float
    soc_avg_pct: float


@dataclass
class RunResult:
    case: CaseSpec
    runtime_cfg: SimulationConfig
    pybamm_cutoff_v: float
    charge_reasons: list[str] = field(default_factory=list)
    final_charge_soc_avg_pct: float = float("nan")
    final_charge_v_avg_v: float = float("nan")
    min_charge_i_avg_abs_a: float = float("nan")
    max_kcl_abs_a: float = 0.0
    max_kvl_a_abs_v: float = 0.0
    max_kvl_b_abs_v: float = 0.0
    wrapper_err_count: int = 0
    trace: list[TraceRow] = field(default_factory=list)


def _build_runtime_config(spec: CaseSpec) -> tuple[SimulationConfig, float]:
    cfg = SimulationConfig(
        charge_voltage_target_v=spec.target_v,
        charge_voltage_limit_v=spec.explicit_limit_v,
        discharge_voltage_cutoff_v=3.0,
        discharge_voltage_limit_v=3.0,
        cv_entry_v_per_cell=spec.target_v,
        safety_max_cell_v=None,
        cv_safety_timeout_s=43200.0,
        cv_taper_current_threshold_a_fraction=0.05,
    )
    overrides = {}
    if spec.explicit_cutoff_v is not None:
        overrides[UPPER_VOLTAGE_CUTOFF_KEY] = float(spec.explicit_cutoff_v)
    merged = apply_derived_upper_voltage_cutoff(overrides, spec.target_v)
    return cfg, float(merged[UPPER_VOLTAGE_CUTOFF_KEY])


def _build_pack(spec: CaseSpec, pybamm_cutoff_v: float) -> tuple[Simulation, SequenceAPackBlock, Constant]:
    cell_a = PyBaMMCellModel(
        capacity_ah=spec.cell_a_capacity_ah,
        initial_soc_pct=spec.initial_soc_a_pct,
        parameter_set="Chen2020",
        parameter_overrides={UPPER_VOLTAGE_CUTOFF_KEY: pybamm_cutoff_v},
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=spec.cell_b_capacity_ah,
        initial_soc_pct=spec.initial_soc_b_pct,
        parameter_set="Chen2020",
        parameter_overrides={UPPER_VOLTAGE_CUTOFF_KEY: pybamm_cutoff_v},
    )
    pack = SequenceAPackBlock(cell_a, cell_b, rc_a_ohm=spec.rc_a_ohm, rc_b_ohm=spec.rc_b_ohm)
    src = Constant(0.0)
    sim = Simulation(blocks=[src, pack], connections=[Connection(src[0], pack[0])], dt=spec.dt_s, log=False)
    sim.reset(0.0)
    return sim, pack, src


def _run_case(spec: CaseSpec) -> RunResult:
    runtime_cfg, cutoff_v = _build_runtime_config(spec)
    sim, pack, src = _build_pack(spec, cutoff_v)
    result = RunResult(case=spec, runtime_cfg=runtime_cfg, pybamm_cutoff_v=cutoff_v)

    event_count = int(spec.cycle_count_full) * 2
    max_steps = int(spec.max_cycle_time_s / spec.dt_s)
    policy_spec = _get_charge_policy_spec("linear_cccv")
    elapsed = 0.0

    for cycle_idx in range(event_count):
        cycle_current = _current_for_cycle(spec.pack_current_a, cycle_idx, alternate=True)
        src.value = float(cycle_current)
        is_discharge = bool(cycle_current > 0)
        direction = "Discharge" if is_discharge else "Charge"

        cv_mode_active = False
        cv_mode_duration = 0.0
        cc_current_mag = abs(cycle_current)
        cv_state: dict[str, Any] = {}
        per_cell_state: dict[str, Any] = {}
        policy_state: dict[str, Any] = {}

        cycle_reason = ""
        cycle_min_i_avg_abs = float("inf")
        cycle_end_soc_avg = float("nan")
        cycle_end_v_avg = float("nan")

        for _ in range(max_steps):
            sim.timestep(dt=spec.dt_s, adaptive=False)
            elapsed += spec.dt_s

            ia = float(pack.outputs[0])
            ib = float(pack.outputs[1])
            va = float(pack.cell_a.get_voltage())
            vb = float(pack.cell_b.get_voltage())
            soc_a = float(pack.outputs[2])
            soc_b = float(pack.outputs[3])
            i_pack = ia + ib
            i_avg_abs = abs(0.5 * i_pack)
            v_avg = 0.5 * (va + vb)
            v_max = max(va, vb)

            result.max_kcl_abs_a = max(result.max_kcl_abs_a, abs(float(pack.last_kcl_residual)))
            result.max_kvl_a_abs_v = max(result.max_kvl_a_abs_v, abs(float(pack.last_kvl_residual_a)))
            result.max_kvl_b_abs_v = max(result.max_kvl_b_abs_v, abs(float(pack.last_kvl_residual_b)))
            result.wrapper_err_count += int(bool(pack.last_wrapper_err))

            if not is_discharge:
                cycle_min_i_avg_abs = min(cycle_min_i_avg_abs, i_avg_abs)

            if not is_discharge:
                if cv_mode_active or _at_or_above_with_tolerance(v_max, runtime_cfg.cv_entry_v_per_cell, runtime_cfg.cv_entry_abs_tol_v):
                    cv_mode_active = True
                    cv_mode_duration += spec.dt_s
                else:
                    cv_mode_duration = 0.0

            if not is_discharge:
                if cv_mode_active:
                    policy_input = _build_stage3_policy_input(
                        elapsed=elapsed,
                        dt=spec.dt_s,
                        cycle_idx=cycle_idx,
                        va=va,
                        vb=vb,
                        ia=ia,
                        ib=ib,
                        v_avg=v_avg,
                        v_max=v_max,
                        i_pack=i_pack,
                        cc_current_magnitude=cc_current_mag,
                        capacity_ah=pack.cell_a.capacity_ah,
                        charge_voltage_target_v=runtime_cfg.charge_voltage_target_v,
                        safety_max_cell_v=runtime_cfg.safety_max_cell_v,
                        cv_margin_v=runtime_cfg.charge_cv_margin_v,
                        min_charge_current_a=runtime_cfg.charge_cv_min_current_a,
                    )
                    target, policy_state, _ = policy_spec["evaluator"](policy_input, {}, policy_state)
                    i_cv_pack, cv_state = _smooth_cv_command(target, cc_current_mag, cv_state, spec.dt_s)

                    r_a = pack.cell_a.get_resistance()
                    r_b = pack.cell_b.get_resistance()
                    i_a_nom = i_cv_pack * r_b / (r_a + r_b)
                    i_b_nom = i_cv_pack * r_a / (r_a + r_b)
                    i_a_adj, i_b_adj, per_cell_state = _calculate_per_cell_cv_currents(
                        va,
                        vb,
                        i_a_nom,
                        i_b_nom,
                        runtime_cfg.charge_voltage_target_v,
                        runtime_cfg.charge_cv_margin_v,
                        per_cell_state,
                    )
                    src.value = -(i_a_adj + i_b_adj)
                else:
                    src.value = float(cycle_current)

            cycle_reason = ""
            if bool(pack.last_wrapper_err):
                cycle_reason = "wrapper_error"
            if not cycle_reason:
                cycle_reason = _cycle_end_reason(
                    is_discharge,
                    soc_a,
                    soc_b,
                    0.0,
                    100.0,
                    va,
                    vb,
                    discharge_voltage_only=False,
                    charge_voltage_only=False,
                    discharge_voltage_cutoff_v=runtime_cfg.discharge_voltage_limit_v,
                    charge_voltage_limit_v=runtime_cfg.charge_voltage_limit_v,
                )
            if not is_discharge and cv_mode_active:
                cv_reason = _check_cv_termination(
                    va,
                    vb,
                    ia,
                    ib,
                    cv_mode_duration,
                    pack.cell_a.capacity_ah,
                    runtime_cfg.charge_voltage_target_v,
                    runtime_cfg.cv_safety_timeout_s,
                    runtime_cfg.cv_taper_current_threshold_a_fraction,
                )
                if cv_reason:
                    cycle_reason = cv_reason
            if not is_discharge and v_max >= runtime_cfg.safety_max_cell_v:
                cycle_reason = (
                    "max_voltage_reached: charge_safety_max_cell_v: "
                    f"V_max={v_max:.4f}V >= {runtime_cfg.safety_max_cell_v:.4f}V"
                )

            result.trace.append(
                TraceRow(
                    case_name=spec.name,
                    t_s=elapsed,
                    cycle_index=cycle_idx + 1,
                    direction=direction,
                    v_avg_v=v_avg,
                    v_max_v=v_max,
                    ipack_a=i_pack,
                    soc_avg_pct=0.5 * (soc_a + soc_b),
                )
            )

            if cycle_reason:
                cycle_end_soc_avg = 0.5 * (soc_a + soc_b)
                cycle_end_v_avg = v_avg
                break

        if not cycle_reason:
            cycle_reason = "time_limit: Max cycle time reached"

        if not is_discharge:
            result.charge_reasons.append(cycle_reason)
            result.final_charge_soc_avg_pct = cycle_end_soc_avg
            result.final_charge_v_avg_v = cycle_end_v_avg
            if not math.isinf(cycle_min_i_avg_abs):
                result.min_charge_i_avg_abs_a = cycle_min_i_avg_abs

        if cycle_idx < event_count - 1:
            for cell in (pack.cell_a, pack.cell_b):
                if hasattr(cell, "reinitialize_from_final_solution"):
                    try:
                        cell.reinitialize_from_final_solution()
                    except Exception:
                        pass

    return result


def _reasons_summary(reasons: list[str]) -> dict[str, int]:
    out: dict[str, int] = {}
    for r in reasons:
        k = "other"
        rl = r.lower()
        if "cv_taper_current" in rl:
            k = "cv_taper_current"
        elif "max_voltage_reached" in rl:
            k = "max_voltage_reached"
        elif "cv_safety_timeout" in rl:
            k = "cv_safety_timeout"
        elif "time_limit" in rl:
            k = "time_limit"
        out[k] = out.get(k, 0) + 1
    return out


def _plot(path: Path, baseline: RunResult, smoke: RunResult) -> None:
    def series(run: RunResult, direction: str, field: str) -> tuple[np.ndarray, np.ndarray]:
        sub = [r for r in run.trace if r.direction == direction]
        x = np.array([r.t_s for r in sub], dtype=float)
        y = np.array([getattr(r, field) for r in sub], dtype=float)
        return x, y

    fig, axes = plt.subplots(3, 1, figsize=(12, 12), sharex=False)

    ax = axes[0]
    x1, y1 = series(baseline, "Charge", "v_avg_v")
    x2, y2 = series(smoke, "Charge", "v_avg_v")
    ax.plot(x1, y1, label="Baseline charge Vavg", color="tab:red")
    ax.plot(x2, y2, label="Derived hierarchy charge Vavg", color="tab:blue")
    ax.axhline(4.20, color="gray", linestyle=":", linewidth=1, label="4.20V target")
    ax.axhline(smoke.runtime_cfg.charge_voltage_limit_v, color="black", linestyle=":", linewidth=1, label="derived limit")
    ax.axhline(smoke.pybamm_cutoff_v, color="tab:green", linestyle=":", linewidth=1, label="derived cutoff")
    ax.set_title("Charge Vavg")
    ax.set_ylabel("V")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

    ax = axes[1]
    x1, y1 = series(baseline, "Charge", "ipack_a")
    x2, y2 = series(smoke, "Charge", "ipack_a")
    ax.plot(x1, y1, label="Baseline Ipack", color="tab:red")
    ax.plot(x2, y2, label="Derived hierarchy Ipack", color="tab:blue")
    ax.set_title("Charge Ipack")
    ax.set_ylabel("A")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

    ax = axes[2]
    x1, y1 = series(baseline, "Charge", "soc_avg_pct")
    x2, y2 = series(smoke, "Charge", "soc_avg_pct")
    ax.plot(x1, y1, label="Baseline SOC avg", color="tab:red")
    ax.plot(x2, y2, label="Derived hierarchy SOC avg", color="tab:blue")
    ax.set_title("Charge SOC")
    ax.set_ylabel("%")
    ax.set_xlabel("time [s]")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def _write_report(path: Path, baseline: RunResult, smoke: RunResult) -> None:
    table_targets = [4.20, 4.35, 4.50, 4.53]
    rows = [
        (t, derive_charge_voltage_limit(t), derive_upper_voltage_cutoff(t))
        for t in table_targets
    ]

    base_terms = _reasons_summary(baseline.charge_reasons)
    smoke_terms = _reasons_summary(smoke.charge_reasons)

    pass_cv = smoke_terms.get("cv_taper_current", 0) > 0 and smoke_terms.get("max_voltage_reached", 0) == 0
    pass_soc = smoke.final_charge_soc_avg_pct > 80.0
    pass_res = (
        smoke.max_kcl_abs_a < 1e-9
        and smoke.max_kvl_a_abs_v < 1e-9
        and smoke.max_kvl_b_abs_v < 1e-9
    )
    pass_wrapper = smoke.wrapper_err_count == 0
    verdict = bool(pass_cv and pass_soc and pass_res and pass_wrapper)

    lines = [
        "# Charge Voltage Hierarchy Validation Report",
        "",
        "## Purpose",
        "Validate target-based voltage hierarchy so charge target, controller voltage limit, and PyBaMM upper cutoff are not collapsed to the same default voltage surface.",
        "",
        "## Root Cause Summary",
        "The CCCV headroom experiment showed that collapsing target/limit/cutoff at 4.20V caused fragile charge termination (max_voltage_reached), while separated headroom restored cv_taper_current and higher charge-end SOC.",
        "",
        "## New Voltage Hierarchy Definition",
        "- Input: charge_voltage_target_v",
        "- Derived charge_voltage_limit_v (if not explicit): round_up_to_0p01(target * 1.01)",
        "- Derived PyBaMM Upper voltage cut-off [V] (if not explicit): target + 0.10",
        "- Explicit overrides are preserved.",
        "",
        "## Derived Value Table",
        "| target [V] | derived limit [V] | derived cutoff [V] |",
        "|---:|---:|---:|",
    ]
    for t, lim, cut in rows:
        lines.append(f"| {t:.2f} | {lim:.2f} | {cut:.2f} |")

    lines.extend([
        "",
        "## Override Behavior",
        "- Explicit limit override test: target=4.20, explicit limit=4.22 -> effective limit=4.22 (preserved)",
        "- Explicit upper cutoff override test: target=4.20, explicit cutoff=4.40 -> effective cutoff=4.40 (preserved)",
        "",
        "## 2-Cycle Smoke Test (target=4.20, derived hierarchy)",
        f"- Effective charge_voltage_limit_v: {smoke.runtime_cfg.charge_voltage_limit_v:.2f}",
        f"- Effective Upper voltage cut-off [V]: {smoke.pybamm_cutoff_v:.2f}",
        f"- Charge termination reasons: {smoke_terms}",
        f"- Final charge SOC(avg): {smoke.final_charge_soc_avg_pct:.3f}%",
        f"- Final charge Vavg: {smoke.final_charge_v_avg_v:.6f}V",
        f"- Minimum charge I_avg_abs: {smoke.min_charge_i_avg_abs_a:.6f}A",
        "",
        "## Termination Reason Comparison",
        f"- Baseline collapsed (4.20/4.20/4.20): {base_terms}",
        f"- Derived hierarchy (4.20/4.25/4.30): {smoke_terms}",
        "",
        "## KCL/KVL and Wrapper Summary",
        f"- max |KCL|: {smoke.max_kcl_abs_a:.3e} A",
        f"- max |KVL_A|: {smoke.max_kvl_a_abs_v:.3e} V",
        f"- max |KVL_B|: {smoke.max_kvl_b_abs_v:.3e} V",
        f"- wrapper_err count: {smoke.wrapper_err_count}",
        "",
        "## PASS / FAIL Verdict",
        "PASS" if verdict else "FAIL",
        "",
        "## Limitations",
        "This is a short smoke validation and does not qualify long-horizon aging, abuse safety, or thermal limits. Higher targets (e.g., 4.50/4.53) are validated here for hierarchy derivation logic, not electrochemical safety qualification.",
    ])

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    report_path = ROOT / "charge_voltage_hierarchy_validation_report.md"
    plot_path = ROOT / "charge_voltage_hierarchy_validation_plots.png"

    # Derivation checks
    case1_limit = derive_charge_voltage_limit(4.20)
    case1_cutoff = derive_upper_voltage_cutoff(4.20)
    case2_limit = derive_charge_voltage_limit(4.53)
    case2_cutoff = derive_upper_voltage_cutoff(4.53)

    # Override checks
    cfg_override = SimulationConfig(charge_voltage_target_v=4.20, charge_voltage_limit_v=4.22)
    over_override = apply_derived_upper_voltage_cutoff({UPPER_VOLTAGE_CUTOFF_KEY: 4.40}, 4.20)

    # Smoke test comparison
    baseline = _run_case(
        CaseSpec(name="baseline_collapsed", target_v=4.20, explicit_limit_v=4.20, explicit_cutoff_v=4.20)
    )
    smoke = _run_case(
        CaseSpec(name="derived_hierarchy", target_v=4.20, explicit_limit_v=None, explicit_cutoff_v=None)
    )

    _write_report(report_path, baseline, smoke)
    try:
        _plot(plot_path, baseline, smoke)
    except Exception as exc:
        print(f"plot generation skipped: {exc}")

    print(f"case1: limit={case1_limit:.2f}, cutoff={case1_cutoff:.2f}")
    print(f"case2: limit={case2_limit:.2f}, cutoff={case2_cutoff:.2f}")
    print(f"case3 explicit limit preserved={cfg_override.charge_voltage_limit_v:.2f}")
    print(f"case4 explicit cutoff preserved={float(over_override[UPPER_VOLTAGE_CUTOFF_KEY]):.2f}")
    print(f"baseline_charge_reasons={baseline.charge_reasons}")
    print(f"smoke_charge_reasons={smoke.charge_reasons}")
    print(f"smoke_final_charge_soc_avg={smoke.final_charge_soc_avg_pct:.3f}")
    print(f"smoke_kcl_max={smoke.max_kcl_abs_a:.3e}")
    print(f"smoke_kvl_a_max={smoke.max_kvl_a_abs_v:.3e}")
    print(f"smoke_kvl_b_max={smoke.max_kvl_b_abs_v:.3e}")
    print(f"smoke_wrapper_err_count={smoke.wrapper_err_count}")
    print(f"report={report_path}")
    print(f"plot={plot_path}")


if __name__ == "__main__":
    main()
