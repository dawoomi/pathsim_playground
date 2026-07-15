from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from pybamm_cell_model import PyBaMMCellModel
from true_parallel_pack_block import TrueParallelPackBlock
from physical_parallel_coupling_block import PhysicalParallelCouplingBlock


@dataclass(frozen=True)
class ValidationConfig:
    initial_soc_a_pct: float = 95.0
    initial_soc_b_pct: float = 95.0
    rc_ohm: float = 0.1
    discharge_current_a: float = 2.0
    dt_s: float = 30.0
    soc_lower_bound_pct: float = 20.0
    rest_duration_s: float = 600.0
    parameter_set: str = "Chen2020"


CASES = [
    ("A", 5.0, 5.0),
    ("B", 5.0, 4.9),
    ("C", 5.0, 4.5),
]


def _build_output_dir() -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts/output") / f"physical_parallel_block_validation_{stamp}"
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


def _max_abs(values: list[float]) -> float:
    if not values:
        return 0.0
    return max(abs(v) for v in values)


def _build_block(name: str, cap_a: float, cap_b: float, cfg: ValidationConfig):
    cell_a = PyBaMMCellModel(
        capacity_ah=cap_a,
        initial_soc_pct=cfg.initial_soc_a_pct,
        parameter_set=cfg.parameter_set,
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=cap_b,
        initial_soc_pct=cfg.initial_soc_b_pct,
        parameter_set=cfg.parameter_set,
    )

    if name == "diagnostic":
        return TrueParallelPackBlock(
            cell_a=cell_a,
            cell_b=cell_b,
            rc_a_ohm=cfg.rc_ohm,
            rc_b_ohm=cfg.rc_ohm,
            warn_branch_current_a=10.0,
            max_branch_current_a=20.0,
        )

    if name == "physical":
        return PhysicalParallelCouplingBlock(
            cell_a=cell_a,
            cell_b=cell_b,
            rpath_a_ohm=cfg.rc_ohm,
            rpath_b_ohm=cfg.rc_ohm,
            parameter_set=cfg.parameter_set,
            warn_branch_current_a=10.0,
            max_branch_current_a=20.0,
        )

    raise ValueError(f"Unknown block type: {name}")


def _capture_row(block_type: str, phase: str, t_s: float, i_pack: float, block) -> dict:
    if block_type == "diagnostic":
        ia = float(block.outputs[0])
        ib = float(block.outputs[1])
        soc_a = float(block.outputs[2])
        soc_b = float(block.outputs[3])
        vbus = float(block.outputs[4])
        term_a = float(block.last_cell_a_voltage_v)
        term_b = float(block.last_cell_b_voltage_v)
        ocv_a = float("nan")
        ocv_b = float("nan")
        eta_a = float("nan")
        eta_b = float("nan")
        bus_res_a = float(block.last_cell_a_voltage_v - ia * block.rc_a_ohm - vbus)
        bus_res_b = float(block.last_cell_b_voltage_v - ib * block.rc_b_ohm - vbus)
    else:
        ia = float(block.outputs[0])
        ib = float(block.outputs[1])
        soc_a = float(block.outputs[2])
        soc_b = float(block.outputs[3])
        vbus = float(block.outputs[4])
        term_a = float(block.outputs[6])
        term_b = float(block.outputs[7])
        ocv_a = float(block.outputs[8])
        ocv_b = float(block.outputs[9])
        eta_a = float(block.outputs[10])
        eta_b = float(block.outputs[11])
        source_a = ocv_a - eta_a
        source_b = ocv_b - eta_b
        bus_res_a = source_a - ia * block.rpath_a_ohm - vbus
        bus_res_b = source_b - ib * block.rpath_b_ohm - vbus

    return {
        "block_type": block_type,
        "phase": phase,
        "time_s": float(t_s),
        "i_pack_a": float(i_pack),
        "i_a_a": float(ia),
        "i_b_a": float(ib),
        "soc_a_pct": float(soc_a),
        "soc_b_pct": float(soc_b),
        "soc_gap_pct": float(soc_a - soc_b),
        "terminal_a_v": float(term_a),
        "terminal_b_v": float(term_b),
        "delta_terminal_v": float(term_a - term_b),
        "ocv_a_v": float(ocv_a),
        "ocv_b_v": float(ocv_b),
        "delta_ocv_v": float(ocv_a - ocv_b) if ocv_a == ocv_a and ocv_b == ocv_b else float("nan"),
        "vbus_v": float(vbus),
        "kcl_residual_a": float((ia + ib) - i_pack),
        "bus_residual_a_v": float(bus_res_a),
        "bus_residual_b_v": float(bus_res_b),
    }


def _simulate_case(block_type: str, cap_a: float, cap_b: float, cfg: ValidationConfig) -> list[dict]:
    block = _build_block(block_type, cap_a, cap_b, cfg)

    rows: list[dict] = []
    t_s = 0.0

    # Discharge until first lower-bound reach.
    for _ in range(4000):
        block.inputs[0] = float(cfg.discharge_current_a)
        block.update(t_s)
        rows.append(_capture_row(block_type, "discharge", t_s, float(cfg.discharge_current_a), block))
        t_s += float(cfg.dt_s)
        if min(float(block.outputs[2]), float(block.outputs[3])) <= float(cfg.soc_lower_bound_pct):
            break

    # Rest phase.
    rest_steps = max(1, int(round(float(cfg.rest_duration_s) / float(cfg.dt_s))))
    for _ in range(rest_steps):
        block.inputs[0] = 0.0
        block.update(t_s)
        rows.append(_capture_row(block_type, "rest", t_s, 0.0, block))
        t_s += float(cfg.dt_s)

    return rows


def _rest_metrics(rows: list[dict]) -> dict:
    rest = [r for r in rows if r["phase"] == "rest"]
    if not rest:
        return {
            "rest_entry_soc_a_pct": 0.0,
            "rest_entry_soc_b_pct": 0.0,
            "rest_entry_delta_terminal_v": 0.0,
            "rest_entry_delta_ocv_v": 0.0,
            "max_abs_ia_rest_a": 0.0,
            "max_abs_ib_rest_a": 0.0,
            "max_abs_vdiff_rest_v": 0.0,
            "integrated_abs_equalization_ah": 0.0,
            "equalization_observed": False,
            "max_abs_vbus_residual_v": 0.0,
            "max_abs_kcl_residual_a": 0.0,
        }

    integ_ah = 0.0
    for i in range(1, len(rest)):
        dt = float(rest[i]["time_s"]) - float(rest[i - 1]["time_s"])
        ia0 = abs(float(rest[i - 1]["i_a_a"]))
        ia1 = abs(float(rest[i]["i_a_a"]))
        integ_ah += 0.5 * (ia0 + ia1) * dt / 3600.0

    return {
        "rest_entry_soc_a_pct": float(rest[0]["soc_a_pct"]),
        "rest_entry_soc_b_pct": float(rest[0]["soc_b_pct"]),
        "rest_entry_delta_terminal_v": float(rest[0]["delta_terminal_v"]),
        "rest_entry_delta_ocv_v": float(rest[0]["delta_ocv_v"]) if rest[0]["delta_ocv_v"] == rest[0]["delta_ocv_v"] else float("nan"),
        "max_abs_ia_rest_a": _max_abs([float(r["i_a_a"]) for r in rest]),
        "max_abs_ib_rest_a": _max_abs([float(r["i_b_a"]) for r in rest]),
        "max_abs_vdiff_rest_v": _max_abs([float(r["delta_terminal_v"]) for r in rest]),
        "integrated_abs_equalization_ah": float(integ_ah),
        "equalization_observed": bool(_max_abs([float(r["i_a_a"]) for r in rest]) > 1e-9),
        "max_abs_vbus_residual_v": _max_abs(
            [float(r["bus_residual_a_v"]) for r in rest] + [float(r["bus_residual_b_v"]) for r in rest]
        ),
        "max_abs_kcl_residual_a": _max_abs([float(r["kcl_residual_a"]) for r in rest]),
    }


def _build_report(summary_rows: list[dict], summary_csv: Path) -> str:
    lines = [
        "# PhysicalParallelCouplingBlock Prototype Validation Report",
        "",
        "## Scope",
        "",
        "- Prototype-only validation of OCV-driven equalization behavior.",
        "- No production integration.",
        "- No modifications to run_simulation or Gate 3 to Gate 7 infrastructure.",
        "- Cases: 5.0/5.0, 5.0/4.9, 5.0/4.5 with symmetric Rc.",
        "",
        "## Comparison Table",
        "",
        "| case | block_type | rest_entry_soc_a | rest_entry_soc_b | rest_entry_delta_terminal_v | rest_entry_delta_ocv_v | max_abs_ia_rest_a | integrated_abs_equalization_ah | equalization_observed | max_abs_vbus_residual_v | max_abs_kcl_residual_a |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|",
    ]

    for r in summary_rows:
        lines.append(
            "| "
            + " | ".join(
                [
                    str(r["case_label"]),
                    str(r["block_type"]),
                    f"{float(r['rest_entry_soc_a_pct']):.6f}",
                    f"{float(r['rest_entry_soc_b_pct']):.6f}",
                    f"{float(r['rest_entry_delta_terminal_v']):.6f}",
                    f"{float(r['rest_entry_delta_ocv_v']):.6f}" if r["rest_entry_delta_ocv_v"] == r["rest_entry_delta_ocv_v"] else "nan",
                    f"{float(r['max_abs_ia_rest_a']):.6f}",
                    f"{float(r['integrated_abs_equalization_ah']):.6f}",
                    str(bool(r["equalization_observed"])),
                    f"{float(r['max_abs_vbus_residual_v']):.3e}",
                    f"{float(r['max_abs_kcl_residual_a']):.3e}",
                ]
            )
            + " |"
        )

    diag_mismatch = [r for r in summary_rows if r["block_type"] == "diagnostic" and r["case_label"] in ("B", "C")]
    phys_mismatch = [r for r in summary_rows if r["block_type"] == "physical" and r["case_label"] in ("B", "C")]

    diag_peak = _max_abs([float(r["max_abs_ia_rest_a"]) for r in diag_mismatch])
    phys_peak = _max_abs([float(r["max_abs_ia_rest_a"]) for r in phys_mismatch])

    if phys_peak > diag_peak + 1e-9:
        verdict = "OCV-driven equalization behavior is observable in prototype and stronger than diagnostic baseline in mismatch cases."
    else:
        verdict = "OCV-driven equalization behavior was not demonstrated above diagnostic baseline in mismatch cases."

    lines.extend(
        [
            "",
            "## Verdict",
            "",
            f"- {verdict}",
            f"- mismatch_peak_rest_current_diagnostic_a: {diag_peak:.6f}",
            f"- mismatch_peak_rest_current_physical_a: {phys_peak:.6f}",
            "",
            "## Reviewer-Safe Interpretation",
            "",
            "- This prototype result is feasibility evidence only.",
            "- It does not constitute physical validation of a final model.",
            "- Near-zero residuals indicate algebraic consistency of each prototype solver, not real-world correctness.",
            "",
            f"- summary_csv: {summary_csv}",
        ]
    )

    return "\n".join(lines) + "\n"


def main() -> None:
    cfg = ValidationConfig()
    out_dir = _build_output_dir()

    summary_rows: list[dict] = []

    for case_label, cap_a, cap_b in CASES:
        for block_type in ("diagnostic", "physical"):
            rows = _simulate_case(block_type, cap_a, cap_b, cfg)
            diag_csv = out_dir / f"{block_type}_case_{case_label}_timeseries.csv"
            _write_csv(diag_csv, rows)

            metrics = _rest_metrics(rows)
            summary_rows.append(
                {
                    "case_label": case_label,
                    "block_type": block_type,
                    "capacity_a_ah": float(cap_a),
                    "capacity_b_ah": float(cap_b),
                    "timeseries_csv": str(diag_csv),
                    **metrics,
                }
            )

    summary_rows = sorted(summary_rows, key=lambda x: (x["case_label"], x["block_type"]))
    summary_csv = out_dir / "physical_parallel_block_validation_summary.csv"
    _write_csv(summary_csv, summary_rows)

    report_path = Path("physical_parallel_block_validation_report.md")
    report_path.write_text(_build_report(summary_rows, summary_csv))

    print(f"number_of_rows: {len(summary_rows)}")
    print(f"summary_csv: {summary_csv}")
    print(f"report_md: {report_path}")


if __name__ == "__main__":
    main()
