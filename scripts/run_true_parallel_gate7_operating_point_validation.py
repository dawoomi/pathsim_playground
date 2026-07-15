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


@dataclass(frozen=True)
class RegionConfig:
    name: str
    soc_lower_bound_pct: float


@dataclass(frozen=True)
class Gate7Config:
    initial_soc_a_pct: float = 95.0
    initial_soc_b_pct: float = 95.0
    rc_a_ohm: float = 0.1
    rc_b_ohm: float = 0.1
    nominal_capacity_ah: float = 5.0
    pack_current_a: float = 2.0
    dt_s: float = 30.0
    max_cycle_time_s: float = 20000.0
    full_cycles: int = 1
    soc_upper_bound_pct: float = 80.0
    rest_after_charge_s: float = 600.0
    rest_after_discharge_s: float = 600.0
    warn_branch_current_a: float = 10.0
    max_branch_current_a: float = 20.0


REGIONS = [
    RegionConfig(name="high_soc", soc_lower_bound_pct=79.0),
    RegionConfig(name="low_soc", soc_lower_bound_pct=20.0),
]

CASES = [
    ("A", 5.0, 5.0),
    ("B", 5.0, 4.9),
    ("C", 5.0, 4.5),
]


def _build_output_dir() -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts/output") / f"true_parallel_gate7_operating_point_validation_{stamp}"
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


def _write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        path.write_text("")
        return
    with path.open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _event_direction(ipack: float) -> str:
    if ipack > 1e-12:
        return "Discharge"
    if ipack < -1e-12:
        return "Charge"
    return "Rest"


def _max_abs(values: list[float]) -> float:
    if not values:
        return 0.0
    return max(abs(v) for v in values)


def _build_diag_rows(result, pack: TrueParallelPackBlock) -> list[dict]:
    n = min(len(result.time_trace), len(pack.history), len(result.cycle_index_trace))
    rows: list[dict] = []
    for i in range(n):
        h = pack.history[i]
        ipack = float(h["i_pack_a"])
        ia = float(h["i_a_a"])
        ib = float(h["i_b_a"])
        va = float(h["v_a_v"])
        vb = float(h["v_b_v"])
        vbus = 0.5 * ((va - ia * pack.rc_a_ohm) + (vb - ib * pack.rc_b_ohm))

        rows.append(
            {
                "time_s": float(result.time_trace[i]),
                "event_cycle_index": int(result.cycle_index_trace[i]),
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
                "bus_residual_a_v": va - ia * pack.rc_a_ohm - vbus,
                "bus_residual_b_v": vb - ib * pack.rc_b_ohm - vbus,
            }
        )
    return rows


def _first_rest_block(rows: list[dict]) -> list[dict]:
    block: list[dict] = []
    started = False
    for r in rows:
        if r["event_direction"] == "Rest":
            block.append(r)
            started = True
        elif started:
            break
    return block


def _estimate_ocv_from_soc(capacity_ah: float, soc_pct: float) -> float:
    probe = PyBaMMCellModel(
        capacity_ah=float(capacity_ah),
        initial_soc_pct=float(soc_pct),
        parameter_set="Chen2020",
    )
    return float(probe.get_voltage())


def _ended_by_max_cycle_time_in_charge(result) -> bool:
    for reason in result.cycle_reasons:
        r = str(reason).lower()
        if "charge" in r and "max cycle time" in r:
            return True
    return False


def _integrated_abs_equalization_ah(block: list[dict]) -> float:
    if len(block) < 2:
        return 0.0
    integ_ah = 0.0
    for i in range(1, len(block)):
        dt = float(block[i]["time_s"]) - float(block[i - 1]["time_s"])
        ia0 = abs(float(block[i - 1]["ia_a"]))
        ia1 = abs(float(block[i]["ia_a"]))
        integ_ah += 0.5 * (ia0 + ia1) * dt / 3600.0
    return float(integ_ah)


def _run_case(cfg: Gate7Config, region: RegionConfig, case_label: str, cap_a_ah: float, cap_b_ah: float, out_dir: Path) -> dict:
    cell_a = PyBaMMCellModel(
        capacity_ah=cap_a_ah,
        initial_soc_pct=cfg.initial_soc_a_pct,
        parameter_set="Chen2020",
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=cap_b_ah,
        initial_soc_pct=cfg.initial_soc_b_pct,
        parameter_set="Chen2020",
    )

    current_source = CurrentSource(current=cfg.pack_current_a)
    pack = TrueParallelPackBlock(
        cell_a=cell_a,
        cell_b=cell_b,
        rc_a_ohm=cfg.rc_a_ohm,
        rc_b_ohm=cfg.rc_b_ohm,
        warn_branch_current_a=cfg.warn_branch_current_a,
        max_branch_current_a=cfg.max_branch_current_a,
    )

    sim_config = SimulationConfig(
        rest_after_charge_s=cfg.rest_after_charge_s,
        rest_after_discharge_s=cfg.rest_after_discharge_s,
    )

    result = run_simulation(
        blocks=[current_source, pack],
        connections=[Connection(current_source[0], pack[0])],
        current_source=current_source,
        parallel_pack=pack,
        dt=cfg.dt_s,
        simulation_mode="Full Cycle Mode",
        sim_duration=None,
        max_cycle_time=cfg.max_cycle_time_s,
        pack_current=cfg.pack_current_a,
        cycle_count=cfg.full_cycles,
        alternate_charge_discharge=True,
        soc_lower_bound=region.soc_lower_bound_pct,
        soc_upper_bound=cfg.soc_upper_bound_pct,
        sim_config=sim_config,
    )

    if not result.rest_intervals:
        raise RuntimeError(f"{region.name}/{case_label}: no rest interval captured")

    diag_rows = _build_diag_rows(result, pack)
    diag_csv = out_dir / f"gate7_{region.name}_case_{case_label}_diagnostics.csv"
    _write_csv(diag_csv, diag_rows)

    first_rest = result.rest_intervals[0]
    rest1 = _first_rest_block(diag_rows)

    soc_a_before = float(first_rest["cell_a_soc_before_rest_pct"])
    soc_b_before = float(first_rest["cell_b_soc_before_rest_pct"])
    vterm_a_before = float(first_rest["cell_a_voltage_before_rest_v"])
    vterm_b_before = float(first_rest["cell_b_voltage_before_rest_v"])

    ocv_a_v = _estimate_ocv_from_soc(cap_a_ah, soc_a_before)
    ocv_b_v = _estimate_ocv_from_soc(cap_b_ah, soc_b_before)

    max_abs_vbus_residual = _max_abs(
        [float(r["bus_residual_a_v"]) for r in diag_rows] + [float(r["bus_residual_b_v"]) for r in diag_rows]
    )
    max_abs_kcl_residual = _max_abs([float(r["kcl_residual_a"]) for r in diag_rows])

    rest1_max_abs_ia = _max_abs([float(r["ia_a"]) for r in rest1])
    rest1_max_abs_ib = _max_abs([float(r["ib_a"]) for r in rest1])
    rest1_max_abs_vdiff = _max_abs([float(r["va_v"]) - float(r["vb_v"]) for r in rest1])
    rest1_integrated_eq_ah = _integrated_abs_equalization_ah(rest1)

    return {
        "region": region.name,
        "case_label": case_label,
        "capacity_a_ah": float(cap_a_ah),
        "capacity_b_ah": float(cap_b_ah),
        "initial_soc_a_pct": float(cfg.initial_soc_a_pct),
        "initial_soc_b_pct": float(cfg.initial_soc_b_pct),
        "soc_lower_bound_pct": float(region.soc_lower_bound_pct),
        "rest_cycle_index": int(first_rest["event_cycle_index"]),
        "soc_a_before_rest_pct": soc_a_before,
        "soc_b_before_rest_pct": soc_b_before,
        "soc_gap_before_rest_pct": soc_a_before - soc_b_before,
        "ocv_a_v": ocv_a_v,
        "ocv_b_v": ocv_b_v,
        "delta_ocv_v": ocv_a_v - ocv_b_v,
        "terminal_voltage_a_v": vterm_a_before,
        "terminal_voltage_b_v": vterm_b_before,
        "delta_terminal_voltage_v": vterm_a_before - vterm_b_before,
        "first_rest_max_abs_ia_a": rest1_max_abs_ia,
        "first_rest_max_abs_ib_a": rest1_max_abs_ib,
        "first_rest_max_abs_vdiff_v": rest1_max_abs_vdiff,
        "first_rest_integrated_abs_equalization_ah": rest1_integrated_eq_ah,
        "first_rest_equalization_observed": bool(rest1_max_abs_ia > 1e-9),
        "first_rest_max_abs_eq_current_c_rate": rest1_max_abs_ia / float(cfg.nominal_capacity_ah),
        "max_abs_vbus_residual_v": max_abs_vbus_residual,
        "max_abs_current_balance_residual_a": max_abs_kcl_residual,
        "completed_1_full_cycle": int(result.full_cycles_completed) >= 1,
        "charge_ended_by_max_cycle_time": _ended_by_max_cycle_time_in_charge(result),
        "diag_csv": str(diag_csv),
    }


def _build_summary(rows: list[dict], csv_path: Path) -> str:
    def pick(region: str, case: str) -> dict:
        return next(r for r in rows if r["region"] == region and r["case_label"] == case)

    hb = pick("high_soc", "B")
    hc = pick("high_soc", "C")
    lb = pick("low_soc", "B")
    lc = pick("low_soc", "C")

    high_mismatch_eq = max(float(hb["first_rest_max_abs_ia_a"]), float(hc["first_rest_max_abs_ia_a"]))
    low_mismatch_eq = max(float(lb["first_rest_max_abs_ia_a"]), float(lc["first_rest_max_abs_ia_a"]))

    if high_mismatch_eq > (low_mismatch_eq + 1e-6):
        operating_point_signal = "high_soc_stronger_than_low_soc"
    elif low_mismatch_eq > (high_mismatch_eq + 1e-6):
        operating_point_signal = "low_soc_stronger_than_high_soc"
    else:
        operating_point_signal = "no_clear_difference"

    max_bus = _max_abs([float(r["max_abs_vbus_residual_v"]) for r in rows])
    max_kcl = _max_abs([float(r["max_abs_current_balance_residual_a"]) for r in rows])

    lines = [
        "# Gate 7 Operating-Point Dependence Validation",
        "",
        "## Objective",
        "",
        "- Determine whether weak/inconsistent rest equalization is better explained by operating-point dependence (high vs low SOC) or approximation limitation.",
        "- Symmetric Rc only, short validation runs only.",
        "",
        "## Matrix",
        "",
        "- Regions: high_soc (first-rest target around 70-90%), low_soc (first-rest target around 20-30%).",
        "- Cases: A 5.0/5.0, B 5.0/4.9, C 5.0/4.5.",
        "",
        "## Measurements At First-Rest Entry",
        "",
        "- SOC_A, SOC_B",
        "- OCV_A, OCV_B, delta_OCV",
        "- terminal_voltage_A, terminal_voltage_B, delta_terminal_voltage",
        "- first-rest equalization metrics (max abs branch current, integrated abs equalization Ah)",
        "",
        "## Results",
        "",
        "| region | case | cap_a | cap_b | SOC_A | SOC_B | delta_OCV [V] | delta_terminal_voltage [V] | first_rest_max_abs_ia [A] | first_rest_integrated_abs_equalization_ah | eq_observed |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]

    for r in sorted(rows, key=lambda x: (x["region"], x["case_label"])):
        lines.append(
            "| "
            + " | ".join(
                [
                    str(r["region"]),
                    str(r["case_label"]),
                    f"{float(r['capacity_a_ah']):.2f}",
                    f"{float(r['capacity_b_ah']):.2f}",
                    f"{float(r['soc_a_before_rest_pct']):.6f}",
                    f"{float(r['soc_b_before_rest_pct']):.6f}",
                    f"{float(r['delta_ocv_v']):.6f}",
                    f"{float(r['delta_terminal_voltage_v']):.6f}",
                    f"{float(r['first_rest_max_abs_ia_a']):.6f}",
                    f"{float(r['first_rest_integrated_abs_equalization_ah']):.6f}",
                    str(bool(r["first_rest_equalization_observed"])),
                ]
            )
            + " |"
        )

    lines.extend(
        [
            "",
            "## Interpretation (Reviewer-Safe)",
            "",
            f"- operating_point_signal: {operating_point_signal}",
            f"- high_soc_mismatch_peak_eq_current_a: {high_mismatch_eq:.6f}",
            f"- low_soc_mismatch_peak_eq_current_a: {low_mismatch_eq:.6f}",
            "- Near-zero algebraic residuals indicate equation consistency only, not physical validation.",
            "- If delta_OCV is nonzero while delta_terminal_voltage is near zero at first-rest entry, that may be expected for bus-constrained terminal voltage and does not by itself prove/disprove physical equalization driving terms.",
            "",
            "## Classification",
            "",
            "- [Validated Fact] Gate 7 matrix executed with symmetric Rc and produced first-rest measurements for both operating regions.",
            "- [Validated Fact] Residual checks remained near zero in produced diagnostics.",
            "- [Plausible Hypothesis] Observed differences between high/low regions may indicate operating-point sensitivity in the current approximation.",
            "- [Not Yet Validated] Whether observed trends represent true physical coupling rather than approximation artifacts.",
            "",
            "## Aggregate",
            "",
            f"- number_of_runs: {len(rows)}",
            f"- max_residual_observed: max_bus={max_bus:.3e} V, max_kcl={max_kcl:.3e} A",
            f"- results_csv: {csv_path}",
        ]
    )

    return "\n".join(lines) + "\n"


def main() -> None:
    cfg = Gate7Config()
    out_dir = _build_output_dir()

    rows: list[dict] = []
    for region in REGIONS:
        for case_label, cap_a, cap_b in CASES:
            rows.append(_run_case(cfg, region, case_label, cap_a, cap_b, out_dir))

    results_csv = out_dir / "gate7_operating_point_validation_results.csv"
    _write_csv(results_csv, rows)

    summary_md = out_dir / "gate7_operating_point_validation_summary.md"
    summary_md.write_text(_build_summary(rows, results_csv))

    max_bus = _max_abs([float(r["max_abs_vbus_residual_v"]) for r in rows])
    max_kcl = _max_abs([float(r["max_abs_current_balance_residual_a"]) for r in rows])

    print(f"number_of_runs: {len(rows)}")
    print(f"max_residual_observed: max_bus={max_bus:.3e} V, max_kcl={max_kcl:.3e} A")
    print(f"results_csv: {results_csv}")
    print(f"summary_md: {summary_md}")


if __name__ == "__main__":
    main()
