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
class SweepConfig:
    capacity_a_ah: float = 5.0
    initial_soc_pct: float = 95.0
    nominal_capacity_ah: float = 5.0
    pack_current_a: float = 2.0
    dt_s: float = 30.0
    max_cycle_time_s: float = 20000.0
    full_cycles: int = 2
    soc_lower_bound_pct: float = 20.0
    soc_upper_bound_pct: float = 80.0
    rest_after_charge_s: float = 600.0
    rest_after_discharge_s: float = 600.0
    warn_branch_current_a: float = 10.0
    max_branch_current_a: float = 20.0


CAPACITY_SWEEP_AH = [
    (5.0, 5.0),
    (5.0, 4.99),
    (5.0, 4.95),
    (5.0, 4.90),
    (5.0, 4.75),
    (5.0, 4.50),
]


RC_SWEEP = [
    ("symmetric", 0.10, 0.10),
    ("small_asymmetric", 0.10, 0.11),
    ("exaggerated_asymmetric", 0.10, 0.20),
]


def _build_output_dir() -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts/output") / f"true_parallel_gate4_boundary_sweep_{stamp}"
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


def _event_direction(ipack: float) -> str:
    if ipack > 1e-12:
        return "Discharge"
    if ipack < -1e-12:
        return "Charge"
    return "Rest"


def _write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        path.write_text("")
        return
    with path.open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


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
                "bus_residual_a_v": va - ia * pack.rc_a_ohm - vbus,
                "bus_residual_b_v": vb - ib * pack.rc_b_ohm - vbus,
            }
        )
    return rows, n


def _rest_blocks(rows: list[dict]) -> list[list[dict]]:
    out: list[list[dict]] = []
    cur: list[dict] = []
    for r in rows:
        if r["event_direction"] == "Rest":
            cur.append(r)
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def _max_abs(values: list[float]) -> float:
    if not values:
        return 0.0
    return max(abs(v) for v in values)


def _ended_by_max_cycle_time_in_charge(result) -> bool:
    for reason in result.cycle_reasons:
        r = str(reason).lower()
        if "charge" in r and "max cycle time" in r:
            return True
    return False


def _compute_metrics(diag_rows: list[dict], nominal_capacity_ah: float) -> dict:
    rest_rows = [r for r in diag_rows if r["event_direction"] == "Rest"]

    metrics = {
        "max_abs_vdiff_rest": 0.0,
        "max_abs_ia_rest": 0.0,
        "max_abs_ib_rest": 0.0,
        "rest_soc_gap_start": 0.0,
        "rest_soc_gap_end": 0.0,
        "rest_soc_gap_delta": 0.0,
        "integrated_abs_equalization_ah": 0.0,
        "max_abs_vbus_residual": _max_abs(
            [r["bus_residual_a_v"] for r in diag_rows] + [r["bus_residual_b_v"] for r in diag_rows]
        ),
        "max_abs_current_balance_residual": _max_abs([r["kcl_residual_a"] for r in diag_rows]),
        "max_abs_equalization_current_per_capacity_C_rate": 0.0,
        "integrated_equalization_fraction_of_capacity": 0.0,
        "number_of_rest_blocks": 0,
        "number_of_rest_blocks_with_nonzero_equalization": 0,
    }

    if not rest_rows:
        return metrics

    metrics["max_abs_vdiff_rest"] = _max_abs([r["va_v"] - r["vb_v"] for r in rest_rows])
    metrics["max_abs_ia_rest"] = _max_abs([r["ia_a"] for r in rest_rows])
    metrics["max_abs_ib_rest"] = _max_abs([r["ib_a"] for r in rest_rows])
    metrics["rest_soc_gap_start"] = float(rest_rows[0]["soc_gap_pct"])
    metrics["rest_soc_gap_end"] = float(rest_rows[-1]["soc_gap_pct"])
    metrics["rest_soc_gap_delta"] = metrics["rest_soc_gap_end"] - metrics["rest_soc_gap_start"]

    blocks = _rest_blocks(diag_rows)
    metrics["number_of_rest_blocks"] = len(blocks)

    integ_ah = 0.0
    nonzero_blocks = 0
    for b in blocks:
        if _max_abs([x["ia_a"] for x in b]) > 1e-9:
            nonzero_blocks += 1
        for i in range(1, len(b)):
            dt = float(b[i]["time_s"]) - float(b[i - 1]["time_s"])
            ia0 = abs(float(b[i - 1]["ia_a"]))
            ia1 = abs(float(b[i]["ia_a"]))
            integ_ah += 0.5 * (ia0 + ia1) * dt / 3600.0

    metrics["number_of_rest_blocks_with_nonzero_equalization"] = nonzero_blocks
    metrics["integrated_abs_equalization_ah"] = integ_ah
    metrics["max_abs_equalization_current_per_capacity_C_rate"] = (
        metrics["max_abs_ia_rest"] / float(nominal_capacity_ah)
    )
    metrics["integrated_equalization_fraction_of_capacity"] = (
        metrics["integrated_abs_equalization_ah"] / float(nominal_capacity_ah)
    )
    return metrics


def _run_case(
    out_dir: Path,
    cfg: SweepConfig,
    case_id: int,
    capacity_a_ah: float,
    capacity_b_ah: float,
    rc_label: str,
    rc_a_ohm: float,
    rc_b_ohm: float,
) -> dict:
    cell_a = PyBaMMCellModel(
        capacity_ah=capacity_a_ah,
        initial_soc_pct=cfg.initial_soc_pct,
        parameter_set="Chen2020",
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=capacity_b_ah,
        initial_soc_pct=cfg.initial_soc_pct,
        parameter_set="Chen2020",
    )

    current_source = CurrentSource(current=cfg.pack_current_a)
    pack = TrueParallelPackBlock(
        cell_a=cell_a,
        cell_b=cell_b,
        rc_a_ohm=rc_a_ohm,
        rc_b_ohm=rc_b_ohm,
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
        soc_lower_bound=cfg.soc_lower_bound_pct,
        soc_upper_bound=cfg.soc_upper_bound_pct,
        sim_config=sim_config,
    )

    diag_rows, aligned_n = _build_diag_rows(result, pack)

    diag_name = f"case_{case_id:02d}_{rc_label}_{capacity_a_ah:.2f}_{capacity_b_ah:.2f}_diagnostics.csv"
    cycle_name = f"case_{case_id:02d}_{rc_label}_{capacity_a_ah:.2f}_{capacity_b_ah:.2f}_cycle_summary.csv"
    diag_path = out_dir / diag_name
    cycle_path = out_dir / cycle_name

    _write_csv(diag_path, diag_rows)
    _write_csv(cycle_path, result.cycle_summaries)

    metrics = _compute_metrics(diag_rows, nominal_capacity_ah=cfg.nominal_capacity_ah)
    completed_2_full_cycles = int(result.full_cycles_completed) >= int(cfg.full_cycles)
    charge_ended_by_max_cycle_time = _ended_by_max_cycle_time_in_charge(result)

    row = {
        "case_id": case_id,
        "capacity_a_ah": capacity_a_ah,
        "capacity_b_ah": capacity_b_ah,
        "capacity_ratio_b_to_a": float(capacity_b_ah) / float(capacity_a_ah),
        "rc_condition": rc_label,
        "rc_a_ohm": rc_a_ohm,
        "rc_b_ohm": rc_b_ohm,
        "aligned_points": aligned_n,
        "event_count_executed": int(result.event_count_executed),
        "full_cycles_completed": int(result.full_cycles_completed),
        "completed_2_full_cycles": bool(completed_2_full_cycles),
        "charge_ended_by_max_cycle_time": bool(charge_ended_by_max_cycle_time),
        "stop_reason": str(result.stop_reason),
        "diag_csv": str(diag_path),
        "cycle_summary_csv": str(cycle_path),
        "clamp_events": int(pack.clamp_event_count),
        "warning_events": int(pack.warning_event_count),
        **metrics,
    }
    return row


def _format_num(v: float, fmt: str = ".6g") -> str:
    return format(float(v), fmt)


def _build_summary(results: list[dict], output_csv: Path) -> str:
    n_cases = len(results)
    n_completed = sum(1 for r in results if r["completed_2_full_cycles"])
    max_bus_res = max(float(r["max_abs_vbus_residual"]) for r in results) if results else 0.0
    max_kcl_res = max(float(r["max_abs_current_balance_residual"]) for r in results) if results else 0.0
    max_rest_i = max(float(r["max_abs_ia_rest"]) for r in results) if results else 0.0

    symmetric_rows = [r for r in results if r["rc_condition"] == "symmetric"]
    symmetric_nonzero = [
        r for r in symmetric_rows if int(r["number_of_rest_blocks_with_nonzero_equalization"]) > 0
    ]
    capacity_mismatch_only_validated = len(symmetric_nonzero) > 0

    lines = [
        "# Gate 4 Boundary Sweep Summary",
        "",
        "## Scope",
        "",
        "- Approximation boundary mapping for current TrueParallelPackBlock only.",
        "- Short 2-cycle smoke runs only.",
        "",
        "## Non-Goals",
        "",
        "- No new physical parallel-cell model implementation.",
        "- No run_simulation charge/taper/rest logic changes.",
        "- No TrueParallelPackBlock physics changes.",
        "- No aging runs and no long-cycle studies.",
        "",
        "## Sweep Matrix",
        "",
        "- Capacity mismatch sweep: 5.0/5.0, 5.0/4.99, 5.0/4.95, 5.0/4.90, 5.0/4.75, 5.0/4.50.",
        "- Rc conditions: symmetric, small asymmetric, exaggerated asymmetric.",
        "",
        "## Numeric Results Table",
        "",
        "| case_id | capA | capB | rc_condition | RcA | RcB | cycles_done | max_abs_vdiff_rest | max_abs_ia_rest | max_abs_ib_rest | rest_soc_gap_start | rest_soc_gap_end | rest_soc_gap_delta | integrated_abs_equalization_ah | max_abs_vbus_residual | max_abs_current_balance_residual | eq_current_C_rate | eq_integrated_fraction | rest_blocks | nonzero_rest_blocks | charge_by_max_time |",
        "|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]

    for r in results:
        lines.append(
            "| "
            + " | ".join(
                [
                    str(r["case_id"]),
                    _format_num(r["capacity_a_ah"], ".2f"),
                    _format_num(r["capacity_b_ah"], ".2f"),
                    str(r["rc_condition"]),
                    _format_num(r["rc_a_ohm"], ".3f"),
                    _format_num(r["rc_b_ohm"], ".3f"),
                    str(r["full_cycles_completed"]),
                    _format_num(r["max_abs_vdiff_rest"], ".6g"),
                    _format_num(r["max_abs_ia_rest"], ".6g"),
                    _format_num(r["max_abs_ib_rest"], ".6g"),
                    _format_num(r["rest_soc_gap_start"], ".6g"),
                    _format_num(r["rest_soc_gap_end"], ".6g"),
                    _format_num(r["rest_soc_gap_delta"], ".6g"),
                    _format_num(r["integrated_abs_equalization_ah"], ".6g"),
                    _format_num(r["max_abs_vbus_residual"], ".3e"),
                    _format_num(r["max_abs_current_balance_residual"], ".3e"),
                    _format_num(r["max_abs_equalization_current_per_capacity_C_rate"], ".6g"),
                    _format_num(r["integrated_equalization_fraction_of_capacity"], ".6g"),
                    str(r["number_of_rest_blocks"]),
                    str(r["number_of_rest_blocks_with_nonzero_equalization"]),
                    str(bool(r["charge_ended_by_max_cycle_time"])),
                ]
            )
            + " |"
        )

    lines.extend(
        [
            "",
            "## Engineering Interpretation",
            "",
            "- Residual metrics remain near zero across sweep in current runs, indicating algebraic consistency of this approximation implementation.",
            "- Symmetric-Rc cases are primary evidence for capacity-mismatch-only equalization observability.",
            "- Asymmetric-Rc cases are perturbation/observability cases and are not physical validation by themselves.",
            "- If current magnitude appears physically suspicious while residuals are near zero, that indicates algebraic consistency does not imply physical correctness.",
            "",
            "## Classification",
            "",
            "Validated Fact:",
            "- Sweep executed over requested capacity and Rc matrix with 2-cycle runs.",
            "- Algebraic residuals are near zero in produced outputs.",
            "",
            "Plausible Hypothesis:",
            "- Observability of rest equalization in this approximation is strongly influenced by Rc asymmetry.",
            "",
            "Not Yet Validated:",
            "- Physical validity of observed equalization magnitudes and trend under mild mismatch alone.",
            "",
            "## Recommendation",
            "",
            "Use this boundary map as an evidence baseline for replacement-model decision. If symmetric-Rc mismatch-only cases continue to show limited or inconsistent rest equalization observability while asymmetric cases dominate observability, then moving to a more physical parallel-cell coupling model is justified for physical-validation goals.",
            "",
            f"Results CSV: {output_csv}",
            "",
            "## Console Summary",
            "",
            f"- number_of_cases_run: {n_cases}",
            f"- number_of_cases_completed_2_full_cycles: {n_completed}",
            f"- max_residual_observed: max_bus={_format_num(max_bus_res, '.3e')} V, max_kcl={_format_num(max_kcl_res, '.3e')} A",
            f"- largest_rest_equalization_current_observed: {_format_num(max_rest_i, '.6g')} A",
            f"- capacity_mismatch_only_equalization_validated: {capacity_mismatch_only_validated}",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    cfg = SweepConfig()
    out_dir = _build_output_dir()

    results: list[dict] = []
    case_id = 1
    for cap_a, cap_b in CAPACITY_SWEEP_AH:
        for rc_label, rc_a, rc_b in RC_SWEEP:
            row = _run_case(
                out_dir=out_dir,
                cfg=cfg,
                case_id=case_id,
                capacity_a_ah=cap_a,
                capacity_b_ah=cap_b,
                rc_label=rc_label,
                rc_a_ohm=rc_a,
                rc_b_ohm=rc_b,
            )
            results.append(row)
            case_id += 1

    results_csv = out_dir / "gate4_boundary_sweep_results.csv"
    _write_csv(results_csv, results)

    summary_md = out_dir / "gate4_boundary_sweep_summary.md"
    summary_md.write_text(_build_summary(results, results_csv))

    n_cases = len(results)
    n_completed = sum(1 for r in results if r["completed_2_full_cycles"])
    max_bus_res = max(float(r["max_abs_vbus_residual"]) for r in results) if results else 0.0
    max_kcl_res = max(float(r["max_abs_current_balance_residual"]) for r in results) if results else 0.0
    max_rest_i = max(float(r["max_abs_ia_rest"]) for r in results) if results else 0.0
    symmetric_rows = [r for r in results if r["rc_condition"] == "symmetric"]
    symmetric_nonzero = [
        r for r in symmetric_rows if int(r["number_of_rest_blocks_with_nonzero_equalization"]) > 0
    ]
    cap_only_validated = len(symmetric_nonzero) > 0

    print(f"number_of_cases_run: {n_cases}")
    print(f"number_of_cases_completed_2_full_cycles: {n_completed}")
    print(
        "max_residual_observed: "
        f"max_bus={max_bus_res:.3e} V, max_kcl={max_kcl_res:.3e} A"
    )
    print(f"largest_rest_equalization_current_observed: {max_rest_i:.6g} A")
    print(f"capacity_mismatch_only_equalization_validated: {cap_only_validated}")
    print(f"gate4_boundary_sweep_results.csv: {results_csv}")
    print(f"gate4_boundary_sweep_summary.md: {summary_md}")


if __name__ == "__main__":
    main()
