from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pathsim import Connection

from current_block import CurrentSource
from pybamm_cell_model import PyBaMMCellModel
from simulation_engine import SimulationConfig, run_simulation
from true_parallel_pack_block import TrueParallelPackBlock


@dataclass
class Gate3Config:
    capacity_a_ah: float = 5.0
    capacity_b_ah: float = 4.9
    initial_soc_pct: float = 95.0
    pack_current_a: float = 2.0
    dt_s: float = 30.0
    max_cycle_time_s: float = 20000.0
    full_cycles: int = 2
    soc_lower_bound_pct: float = 20.0
    soc_upper_bound_pct: float = 80.0
    rc_a_ohm: float = 0.1
    rc_b_ohm: float = 0.1
    rest_after_charge_s: float = 600.0
    rest_after_discharge_s: float = 600.0
    warn_branch_current_a: float = 10.0
    max_branch_current_a: float = 20.0


def _build_output_dir() -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts/output") / f"true_parallel_gate3_mismatch_smoke_{stamp}"
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


@dataclass
class Gate3CaseResult:
    label: str
    rc_a_ohm: float
    rc_b_ohm: float
    result: object
    pack: TrueParallelPackBlock
    diag_rows: list[dict]
    aligned_n: int
    cycle_summary_csv: Path
    diag_csv: Path
    full_cycles_ok: bool
    rest_nonzero: bool
    rest_gap_reduced: bool
    charge_no_max_time: bool
    cell_b_first: bool
    kcl_ok: bool
    vbus_ok: bool
    max_kcl: float
    max_bus_res: float
    clamp_events: int
    warning_events: int


def _event_direction(ipack: float) -> str:
    if ipack > 1e-12:
        return "Discharge"
    if ipack < -1e-12:
        return "Charge"
    return "Rest"


def _write_cycle_summary_csv(path: Path, cycle_summaries: list[dict]) -> None:
    if not cycle_summaries:
        path.write_text("")
        return

    keys: list[str] = []
    seen = set()
    for row in cycle_summaries:
        for k in row.keys():
            if k not in seen:
                seen.add(k)
                keys.append(k)

    with path.open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=keys)
        writer.writeheader()
        writer.writerows(cycle_summaries)


def _build_diag_rows(result, pack: TrueParallelPackBlock) -> tuple[list[dict], int]:
    n = min(len(result.time_trace), len(pack.history), len(result.cycle_index_trace))
    rows: list[dict] = []

    for i in range(n):
        h = pack.history[i]
        event_index = int(result.cycle_index_trace[i])
        ipack = float(h["i_pack_a"])
        ia = float(h["i_a_a"])
        ib = float(h["i_b_a"])
        va = float(h["v_a_v"])
        vb = float(h["v_b_v"])

        vbus = 0.5 * ((va - ia * pack.rc_a_ohm) + (vb - ib * pack.rc_b_ohm))
        bus_res_a = va - ia * pack.rc_a_ohm - vbus
        bus_res_b = vb - ib * pack.rc_b_ohm - vbus

        rows.append(
            {
                "time_s": float(result.time_trace[i]),
                "event_cycle_index": event_index,
                "full_cycle_index": int((event_index + 1) // 2),
                "event_direction": _event_direction(ipack),
                "ipack_a": ipack,
                "ia_a": ia,
                "ib_a": ib,
                "va_v": va,
                "vb_v": vb,
                "vbus_v": vbus,
                "soc_a_pct": float(result.soc_a_trace[i]),
                "soc_b_pct": float(result.soc_b_trace[i]),
                "soc_gap_pct": float(result.soc_a_trace[i] - result.soc_b_trace[i]),
                "kcl_residual_a": ia + ib - ipack,
                "bus_residual_a_v": bus_res_a,
                "bus_residual_b_v": bus_res_b,
                "clamped": bool(h["clamped"]),
            }
        )

    return rows, n


def _write_diag_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        path.write_text("")
        return
    with path.open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _rest_equalization_checks(result) -> tuple[bool, bool]:
    rest_intervals = getattr(result, "rest_intervals", [])
    if not rest_intervals:
        return False, False

    nonzero_opposite = False
    soc_gap_decrease = False
    for row in rest_intervals:
        max_branch = float(row.get("max_abs_branch_current_during_rest_a", 0.0))
        pack_abs = abs(float(row.get("max_abs_pack_current_during_rest_a", 0.0)))
        if max_branch > 1e-9 and pack_abs < max_branch:
            nonzero_opposite = True

        before_gap = abs(float(row.get("soc_divergence_before_rest_pct", 0.0)))
        after_gap = abs(float(row.get("soc_divergence_after_rest_pct", 0.0)))
        if after_gap < before_gap - 1e-12:
            soc_gap_decrease = True

    return nonzero_opposite, soc_gap_decrease


def _no_charge_max_cycle_termination(result) -> bool:
    for reason in result.cycle_reasons:
        r = str(reason).lower()
        if "charge" in r and "max cycle time" in r:
            return False
    return True


def _cell_b_lower_bound_first(result) -> bool:
    for reason in result.cycle_reasons:
        r = str(reason).lower()
        if "discharge" in r and "cell b soc <= lower bound" in r:
            return True
    return False


def _evaluate_case(
    config: Gate3Config,
    label: str,
    rc_a_ohm: float,
    rc_b_ohm: float,
    out_dir: Path,
) -> Gate3CaseResult:
    cell_a = PyBaMMCellModel(
        capacity_ah=config.capacity_a_ah,
        initial_soc_pct=config.initial_soc_pct,
        parameter_set="Chen2020",
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=config.capacity_b_ah,
        initial_soc_pct=config.initial_soc_pct,
        parameter_set="Chen2020",
    )

    current_source = CurrentSource(current=config.pack_current_a)
    pack = TrueParallelPackBlock(
        cell_a=cell_a,
        cell_b=cell_b,
        rc_a_ohm=rc_a_ohm,
        rc_b_ohm=rc_b_ohm,
        warn_branch_current_a=config.warn_branch_current_a,
        max_branch_current_a=config.max_branch_current_a,
    )

    sim_config = SimulationConfig(
        rest_after_charge_s=config.rest_after_charge_s,
        rest_after_discharge_s=config.rest_after_discharge_s,
    )

    result = run_simulation(
        blocks=[current_source, pack],
        connections=[Connection(current_source[0], pack[0])],
        current_source=current_source,
        parallel_pack=pack,
        dt=config.dt_s,
        simulation_mode="Full Cycle Mode",
        sim_duration=None,
        max_cycle_time=config.max_cycle_time_s,
        pack_current=config.pack_current_a,
        cycle_count=config.full_cycles,
        alternate_charge_discharge=True,
        soc_lower_bound=config.soc_lower_bound_pct,
        soc_upper_bound=config.soc_upper_bound_pct,
        sim_config=sim_config,
    )

    if label == "Gate 3A":
        cycle_summary_csv = out_dir / "gate3a_symmetric_cycle_summary.csv"
        diag_csv = out_dir / "gate3a_symmetric_true_parallel_diagnostics.csv"
    else:
        cycle_summary_csv = out_dir / "gate3b_asymmetric_cycle_summary.csv"
        diag_csv = out_dir / "gate3b_asymmetric_true_parallel_diagnostics.csv"

    _write_cycle_summary_csv(cycle_summary_csv, result.cycle_summaries)
    diag_rows, aligned_n = _build_diag_rows(result, pack)
    _write_diag_csv(diag_csv, diag_rows)

    full_cycles_ok = int(result.full_cycles_completed) >= int(config.full_cycles)
    rest_nonzero, rest_gap_reduced = _rest_equalization_checks(result)
    charge_no_max_time = _no_charge_max_cycle_termination(result)
    cell_b_first = _cell_b_lower_bound_first(result)
    max_kcl = max(abs(float(r["kcl_residual_a"])) for r in diag_rows) if diag_rows else float("inf")
    max_bus_res = (
        max(max(abs(float(r["bus_residual_a_v"])), abs(float(r["bus_residual_b_v"]))) for r in diag_rows)
        if diag_rows
        else float("inf")
    )
    kcl_ok = max_kcl <= 1e-9
    vbus_ok = max_bus_res <= 1e-9

    return Gate3CaseResult(
        label=label,
        rc_a_ohm=rc_a_ohm,
        rc_b_ohm=rc_b_ohm,
        result=result,
        pack=pack,
        diag_rows=diag_rows,
        aligned_n=aligned_n,
        cycle_summary_csv=cycle_summary_csv,
        diag_csv=diag_csv,
        full_cycles_ok=full_cycles_ok,
        rest_nonzero=rest_nonzero,
        rest_gap_reduced=rest_gap_reduced,
        charge_no_max_time=charge_no_max_time,
        cell_b_first=cell_b_first,
        kcl_ok=kcl_ok,
        vbus_ok=vbus_ok,
        max_kcl=max_kcl,
        max_bus_res=max_bus_res,
        clamp_events=int(pack.clamp_event_count),
        warning_events=int(pack.warning_event_count),
    )


def _build_summary_text(config: Gate3Config, gate3a: Gate3CaseResult, gate3b: Gate3CaseResult) -> str:
    gate3a_residual_pass = gate3a.full_cycles_ok and gate3a.kcl_ok and gate3a.vbus_ok and gate3a.charge_no_max_time
    gate3b_pass = all(
        [
            gate3b.full_cycles_ok,
            gate3b.rest_nonzero,
            gate3b.rest_gap_reduced,
            gate3b.kcl_ok,
            gate3b.vbus_ok,
            gate3b.charge_no_max_time,
            gate3b.clamp_events == 0,
            gate3b.warning_events == 0,
        ]
    )

    overall_harness_pass = gate3a_residual_pass and gate3b_pass

    lines = [
        "# Gate 3 True Parallel Mild Mismatch Smoke Summary",
        "",
        "## Scope and Interpretation",
        "",
        "The Gate 3 PASS validates algebraic-block diagnostic behavior under an observable branch asymmetry. It does not prove that mild capacity mismatch alone produces physically meaningful rest equalization. In the symmetric-Rc case, Va and Vb can remain locked and rest current can remain zero. Therefore the asymmetric-Rc case is a diagnostic observability case, not final physical truth.",
        "",
        "Sign convention remains: positive branch current means discharge current from cell into pack.",
        "",
        "## Configuration",
        "",
        f"- Cell A capacity [Ah]: {config.capacity_a_ah}",
        f"- Cell B capacity [Ah]: {config.capacity_b_ah}",
        f"- Initial SOC A/B [%]: {config.initial_soc_pct}/{config.initial_soc_pct}",
        f"- Full cycles requested: {config.full_cycles}",
        f"- Pack current magnitude [A]: {config.pack_current_a}",
        f"- dt [s]: {config.dt_s}",
        f"- Max cycle time [s]: {config.max_cycle_time_s}",
        f"- SOC bounds [%]: {config.soc_lower_bound_pct} to {config.soc_upper_bound_pct}",
        f"- RcA/RcB [Ohm]: {config.rc_a_ohm}/{config.rc_b_ohm}",
        f"- Rest after discharge [s]: {config.rest_after_discharge_s}",
        f"- Rest after charge [s]: {config.rest_after_charge_s}",
        f"- Charge target [V]: {SimulationConfig().charge_voltage_target_v}",
        f"- CV taper fraction: {SimulationConfig().cv_taper_current_threshold_a_fraction}",
        "",
        "## Artifacts",
        "",
        f"- gate3a_symmetric_cycle_summary.csv: {gate3a.cycle_summary_csv}",
        f"- gate3a_symmetric_true_parallel_diagnostics.csv: {gate3a.diag_csv}",
        f"- gate3b_asymmetric_cycle_summary.csv: {gate3b.cycle_summary_csv}",
        f"- gate3b_asymmetric_true_parallel_diagnostics.csv: {gate3b.diag_csv}",
        "",
        "## Gate 3A (Symmetric Rc)",
        "",
        f"- RcA/RcB [Ohm]: {gate3a.rc_a_ohm}/{gate3a.rc_b_ohm}",
        f"- Full cycles complete: {'YES' if gate3a.full_cycles_ok else 'NO'} ({gate3a.result.full_cycles_completed}/{config.full_cycles})",
        f"- Rest equalization observable: {'YES' if gate3a.rest_nonzero else 'NO'}",
        f"- SOC gap decreases during rest: {'YES' if gate3a.rest_gap_reduced else 'NO'}",
        f"- Charge terminates normally (not max cycle time): {'YES' if gate3a.charge_no_max_time else 'NO'}",
        f"- Cell B lower-bound first: {'YES' if gate3a.cell_b_first else 'NO'}",
        f"- KCL residual check: {'PASS' if gate3a.kcl_ok else 'FAIL'} (max abs={gate3a.max_kcl:.3e} A)",
        f"- Vbus residual check: {'PASS' if gate3a.vbus_ok else 'FAIL'} (max abs={gate3a.max_bus_res:.3e} V)",
        f"- Clamp/Warning events: {gate3a.clamp_events}/{gate3a.warning_events}",
        f"- Gate 3A status: {'OBSERVABILITY LIMITED / PASS (residual checks)' if gate3a_residual_pass else 'FAIL'}",
        "",
        "## Gate 3B (Small Asymmetric Rc)",
        "",
        f"- RcA/RcB [Ohm]: {gate3b.rc_a_ohm}/{gate3b.rc_b_ohm}",
        f"- Full cycles complete: {'YES' if gate3b.full_cycles_ok else 'NO'} ({gate3b.result.full_cycles_completed}/{config.full_cycles})",
        f"- Rest equalization observable: {'YES' if gate3b.rest_nonzero else 'NO'}",
        f"- SOC gap decreases during rest: {'YES' if gate3b.rest_gap_reduced else 'NO'}",
        f"- Charge terminates normally (not max cycle time): {'YES' if gate3b.charge_no_max_time else 'NO'}",
        f"- Cell B lower-bound first: {'YES' if gate3b.cell_b_first else 'NO'}",
        f"- KCL residual check: {'PASS' if gate3b.kcl_ok else 'FAIL'} (max abs={gate3b.max_kcl:.3e} A)",
        f"- Vbus residual check: {'PASS' if gate3b.vbus_ok else 'FAIL'} (max abs={gate3b.max_bus_res:.3e} V)",
        f"- Clamp/Warning events: {gate3b.clamp_events}/{gate3b.warning_events}",
        f"- Gate 3B status: {'PASS' if gate3b_pass else 'FAIL'}",
        "",
        "## Gate 3B Pass Criteria",
        "",
        f"- 2 full cycles complete: {'PASS' if gate3b.full_cycles_ok else 'FAIL'}",
        f"- During rest, Ia/Ib nonzero opposite-sign when Va!=Vb: {'PASS' if gate3b.rest_nonzero else 'FAIL'}",
        f"- SOC gap decreases during rest: {'PASS' if gate3b.rest_gap_reduced else 'FAIL'}",
        f"- Ia + Ib ~= Ipack: {'PASS' if gate3b.kcl_ok else 'FAIL'} (max abs KCL residual={gate3b.max_kcl:.3e} A)",
        f"- Va - Ia*RcA ~= Vbus: {'PASS' if gate3b.vbus_ok else 'FAIL'}",
        f"- Vb - Ib*RcB ~= Vbus: {'PASS' if gate3b.vbus_ok else 'FAIL'}",
        f"- Charge not terminated by max cycle time: {'PASS' if gate3b.charge_no_max_time else 'FAIL'}",
        f"- No clamp/warning events: {'PASS' if gate3b.clamp_events == 0 and gate3b.warning_events == 0 else 'FAIL'}",
        "",
        f"Overall: {'PASS for diagnostic harness, NOT YET VALIDATED for physical capacity-mismatch-only equalization.' if overall_harness_pass else 'FAIL'}",
        "",
        "## Termination Reasons (Gate 3A)",
        "",
    ]

    if gate3a.result.cycle_reasons:
        for r in gate3a.result.cycle_reasons:
            lines.append(f"- {r}")
    else:
        lines.append("- No cycle reasons recorded")

    lines.extend([
        "",
        "## Termination Reasons (Gate 3B)",
        "",
    ])

    if gate3b.result.cycle_reasons:
        for r in gate3b.result.cycle_reasons:
            lines.append(f"- {r}")
    else:
        lines.append("- No cycle reasons recorded")

    return "\n".join(lines) + "\n"


def main() -> None:
    config = Gate3Config()
    out_dir = _build_output_dir()

    gate3a = _evaluate_case(
        config=config,
        label="Gate 3A",
        rc_a_ohm=0.1,
        rc_b_ohm=0.1,
        out_dir=out_dir,
    )

    gate3b = _evaluate_case(
        config=config,
        label="Gate 3B",
        rc_a_ohm=0.1,
        rc_b_ohm=0.11,
        out_dir=out_dir,
    )

    summary_md = out_dir / "gate3_true_parallel_summary.md"
    summary_text = _build_summary_text(
        config=config,
        gate3a=gate3a,
        gate3b=gate3b,
    )
    summary_md.write_text(summary_text)

    gate3a_residual_pass = gate3a.full_cycles_ok and gate3a.kcl_ok and gate3a.vbus_ok and gate3a.charge_no_max_time
    gate3b_pass = all(
        [
            gate3b.full_cycles_ok,
            gate3b.rest_nonzero,
            gate3b.rest_gap_reduced,
            gate3b.kcl_ok,
            gate3b.vbus_ok,
            gate3b.charge_no_max_time,
            gate3b.clamp_events == 0,
            gate3b.warning_events == 0,
        ]
    )

    print(f"Gate 3A: {'OBSERVABILITY LIMITED / PASS for residuals' if gate3a_residual_pass else 'FAIL'}")
    print(f"Gate 3B: {'PASS' if gate3b_pass else 'FAIL'}")
    if gate3a_residual_pass and gate3b_pass:
        print("Overall: PASS for diagnostic harness, NOT YET VALIDATED for physical capacity-mismatch-only equalization.")
    else:
        print("Overall: FAIL")

    print(f"gate3a_symmetric_cycle_summary.csv: {gate3a.cycle_summary_csv}")
    print(f"gate3a_symmetric_true_parallel_diagnostics.csv: {gate3a.diag_csv}")
    print(f"gate3b_asymmetric_cycle_summary.csv: {gate3b.cycle_summary_csv}")
    print(f"gate3b_asymmetric_true_parallel_diagnostics.csv: {gate3b.diag_csv}")
    print(f"gate3_true_parallel_summary.md: {summary_md}")


if __name__ == "__main__":
    main()
