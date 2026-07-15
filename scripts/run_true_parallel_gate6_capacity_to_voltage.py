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
class Gate6Config:
    initial_soc_a_pct: float = 95.0
    initial_soc_b_pct: float = 95.0
    rc_a_ohm: float = 0.1
    rc_b_ohm: float = 0.1
    pack_current_a: float = 2.0
    dt_s: float = 30.0
    max_cycle_time_s: float = 20000.0
    full_cycles: int = 1
    soc_lower_bound_pct: float = 20.0
    soc_upper_bound_pct: float = 80.0
    rest_after_charge_s: float = 600.0
    rest_after_discharge_s: float = 600.0
    warn_branch_current_a: float = 10.0
    max_branch_current_a: float = 20.0


CASES = [
    ("A", 5.0, 5.0),
    ("B", 5.0, 4.9),
    ("C", 5.0, 4.5),
]


def _build_output_dir() -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts/output") / f"true_parallel_gate6_capacity_to_voltage_{stamp}"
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


def _estimate_ocv_from_soc(capacity_ah: float, soc_pct: float) -> float:
    # OCV proxy from zero-current initialized DFN at target SOC.
    probe = PyBaMMCellModel(
        capacity_ah=float(capacity_ah),
        initial_soc_pct=float(soc_pct),
        parameter_set="Chen2020",
    )
    return float(probe.get_voltage())


def _run_case(cfg: Gate6Config, case_label: str, cap_a_ah: float, cap_b_ah: float) -> dict:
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
        soc_lower_bound=cfg.soc_lower_bound_pct,
        soc_upper_bound=cfg.soc_upper_bound_pct,
        sim_config=sim_config,
    )

    if not result.rest_intervals:
        raise RuntimeError(f"Case {case_label}: no rest interval captured")

    first_rest = result.rest_intervals[0]
    soc_a_before = float(first_rest["cell_a_soc_before_rest_pct"])
    soc_b_before = float(first_rest["cell_b_soc_before_rest_pct"])
    va_v = float(first_rest["cell_a_voltage_before_rest_v"])
    vb_v = float(first_rest["cell_b_voltage_before_rest_v"])

    ocv_a_v = _estimate_ocv_from_soc(cap_a_ah, soc_a_before)
    ocv_b_v = _estimate_ocv_from_soc(cap_b_ah, soc_b_before)

    return {
        "case_label": case_label,
        "capacity_a_ah": float(cap_a_ah),
        "capacity_b_ah": float(cap_b_ah),
        "initial_soc_a_pct": float(cfg.initial_soc_a_pct),
        "initial_soc_b_pct": float(cfg.initial_soc_b_pct),
        "rest_cycle_index": int(first_rest["event_cycle_index"]),
        "soc_a_before_rest_pct": soc_a_before,
        "soc_b_before_rest_pct": soc_b_before,
        "soc_gap_before_rest_pct": soc_a_before - soc_b_before,
        "ocv_a_v": ocv_a_v,
        "ocv_b_v": ocv_b_v,
        "ocv_gap_v": ocv_a_v - ocv_b_v,
        "va_before_rest_v": va_v,
        "vb_before_rest_v": vb_v,
        "va_minus_vb_before_rest_v": va_v - vb_v,
        "completed_1_full_cycle": int(result.full_cycles_completed) >= 1,
        "charge_ended_by_max_cycle_time": any(
            "charge" in str(r).lower() and "max cycle time" in str(r).lower()
            for r in result.cycle_reasons
        ),
    }


def _build_summary(rows: list[dict], csv_path: Path) -> str:
    if not rows:
        return "# Gate 6 Capacity->Voltage Summary\n\nNo data.\n"

    base = next(r for r in rows if r["case_label"] == "A")
    b = next(r for r in rows if r["case_label"] == "B")
    c = next(r for r in rows if r["case_label"] == "C")

    q_answer = (
        abs(float(b["ocv_gap_v"])) > 1e-6
        or abs(float(c["ocv_gap_v"])) > 1e-6
        or abs(float(b["va_minus_vb_before_rest_v"])) > 1e-6
        or abs(float(c["va_minus_vb_before_rest_v"])) > 1e-6
    )

    lines = [
        "# Gate 6 Capacity Mismatch -> Voltage Mismatch",
        "",
        "## Question",
        "",
        "> Capacity mismatch가 결국 Voltage mismatch를 만들어내는가?",
        "",
        "## Measurement Point",
        "",
        "- First rest start boundary (just before rest begins after first discharge event)",
        "- Recorded: SOC_A, SOC_B, OCV_A, OCV_B, Va-Vb",
        "",
        "## Results",
        "",
        "| case | cap_a [Ah] | cap_b [Ah] | SOC_A before rest [%] | SOC_B before rest [%] | OCV_A [V] | OCV_B [V] | OCV_A-OCV_B [V] | Va-Vb before rest [V] |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for r in rows:
        lines.append(
            "| "
            + " | ".join(
                [
                    str(r["case_label"]),
                    f"{float(r['capacity_a_ah']):.2f}",
                    f"{float(r['capacity_b_ah']):.2f}",
                    f"{float(r['soc_a_before_rest_pct']):.6f}",
                    f"{float(r['soc_b_before_rest_pct']):.6f}",
                    f"{float(r['ocv_a_v']):.6f}",
                    f"{float(r['ocv_b_v']):.6f}",
                    f"{float(r['ocv_gap_v']):.6f}",
                    f"{float(r['va_minus_vb_before_rest_v']):.6f}",
                ]
            )
            + " |"
        )

    lines.extend(
        [
            "",
            "## Direct Answer",
            "",
            f"- Answer: {'YES' if q_answer else 'NO'}",
            "- Interpretation:",
            "  - Case A (5.0/5.0) is the baseline with near-zero mismatch.",
            "  - Cases B/C isolate capacity mismatch at identical initial SOC.",
            "  - Non-zero OCV gap and/or Va-Vb at rest boundary indicates capacity mismatch can create voltage mismatch through SOC divergence.",
            "",
            "## Delta vs Case A",
            "",
            f"- Case B: d(OCV gap)={float(b['ocv_gap_v']) - float(base['ocv_gap_v']):.6f} V, d(Va-Vb)={float(b['va_minus_vb_before_rest_v']) - float(base['va_minus_vb_before_rest_v']):.6f} V",
            f"- Case C: d(OCV gap)={float(c['ocv_gap_v']) - float(base['ocv_gap_v']):.6f} V, d(Va-Vb)={float(c['va_minus_vb_before_rest_v']) - float(base['va_minus_vb_before_rest_v']):.6f} V",
            "",
            f"- gate6_results.csv: {csv_path}",
        ]
    )

    return "\n".join(lines) + "\n"


def main() -> None:
    cfg = Gate6Config()
    out_dir = _build_output_dir()

    rows = [_run_case(cfg, case, cap_a, cap_b) for case, cap_a, cap_b in CASES]
    rows = sorted(rows, key=lambda x: x["case_label"])

    results_csv = out_dir / "gate6_capacity_to_voltage_results.csv"
    _write_csv(results_csv, rows)

    summary_md = out_dir / "gate6_capacity_to_voltage_summary.md"
    summary_md.write_text(_build_summary(rows, results_csv))

    answered_yes = any(
        abs(float(r["ocv_gap_v"])) > 1e-6 or abs(float(r["va_minus_vb_before_rest_v"])) > 1e-6
        for r in rows
        if r["case_label"] in ("B", "C")
    )

    print(f"number_of_cases_run: {len(rows)}")
    print(f"question_answer: {'YES' if answered_yes else 'NO'}")
    print(f"results_csv: {results_csv}")
    print(f"summary_md: {summary_md}")


if __name__ == "__main__":
    main()
