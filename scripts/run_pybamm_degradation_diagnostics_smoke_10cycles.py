from __future__ import annotations

import csv
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from current_block import CurrentSource
from experiment_report import ExperimentReport
from parallel_pack_block import ParallelPackBlock
from pathsim import Connection
from pybamm_cell_model import PyBaMMCellModel
from simulation_engine import SimulationConfig, SimulationResult, run_simulation

SEARCH_TERMS = [
    "resistance",
    "overpotential",
    "sei",
    "loss of lithium",
    "loss of active material",
    "plating",
    "electrolyte",
    "ohmic",
]

PROXY_LABEL = "SOC-based current-sharing resistance proxy [Ohm]"
PROXY_DISCLAIMER = (
    "This resistance proxy is derived from SOC and used for current-sharing calculations. "
    "It is not a direct PyBaMM degradation-resistance metric."
)


def _build_cells(aging_on: bool) -> tuple[PyBaMMCellModel, PyBaMMCellModel]:
    if aging_on:
        model_options = {
            "SEI": ("reaction limited", "none"),
            "loss of active material": "reaction-driven",
        }
        parameter_overrides = {
            "SEI kinetic rate constant [m.s-1]": 1e-10,
            "Negative electrode reaction-driven LAM factor [m3.mol-1]": 1e-6,
            "Positive electrode reaction-driven LAM factor [m3.mol-1]": 1e-6,
        }
    else:
        model_options = {}
        parameter_overrides = {}

    cell_a = PyBaMMCellModel(
        capacity_ah=3.0,
        initial_soc_pct=99.0,
        parameter_set="Chen2020",
        parameter_overrides=parameter_overrides,
        model_options=model_options,
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=2.7,
        initial_soc_pct=99.0,
        parameter_set="Chen2020",
        parameter_overrides=parameter_overrides,
        model_options=model_options,
    )
    return cell_a, cell_b


def _run_case(aging_on: bool, out_root: Path, sim_config: SimulationConfig) -> dict[str, Any]:
    case_name = "aging_on" if aging_on else "aging_off"
    case_dir = out_root / case_name
    case_dir.mkdir(parents=True, exist_ok=True)

    cell_a, cell_b = _build_cells(aging_on=aging_on)
    src = CurrentSource(current=2.0)
    pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b, current_sharing_source="Placeholder Resistance")

    t0 = time.perf_counter()
    result: SimulationResult = run_simulation(
        blocks=[src, pack],
        connections=[Connection(src[0], pack[0])],
        current_source=src,
        parallel_pack=pack,
        dt=60.0,
        simulation_mode="Full Cycle Mode",
        sim_duration=None,
        max_cycle_time=72000.0,
        pack_current=2.0,
        cycle_count=10,
        alternate_charge_discharge=True,
        soc_lower_bound=0.0,
        soc_upper_bound=100.0,
        discharge_voltage_only=True,
        charge_voltage_only=True,
        sim_config=sim_config,
    )
    runtime_wall_s = time.perf_counter() - t0

    report = ExperimentReport(
        sim_result=result,
        sim_config=sim_config,
        pack_current=2.0,
        capacity_a_ah=3.0,
        capacity_b_ah=2.7,
        cell_model_backend="PyBaMMCellModel",
        runtime_wall_s=runtime_wall_s,
        experiment_name=f"pybamm_degradation_diagnostics_smoke_{case_name}",
    )
    report_paths = report.save(case_dir)
    report_dict = report.to_dict()

    return {
        "case": case_name,
        "aging_on": bool(aging_on),
        "runtime_wall_s": runtime_wall_s,
        "completed_events": int(result.completed_cycles),
        "completed_full_cycles": int(result.full_cycles_completed),
        "requested_full_cycles": int(result.full_cycle_count_requested),
        "stop_reason": result.stop_reason,
        "report_paths": report_paths,
        "report": report_dict,
    }


def _index_keyword_variables(case_report: dict[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    out: dict[tuple[str, str], dict[str, Any]] = {}
    availability = case_report.get("pybamm_variable_availability_report", {})
    cells = availability.get("cells", {}) if isinstance(availability, dict) else {}
    for cell_name, cell_payload in cells.items():
        matched = cell_payload.get("matched_variables", {}) if isinstance(cell_payload, dict) else {}
        for var_name, var_payload in matched.items():
            out[(str(cell_name), str(var_name))] = dict(var_payload)
    return out


def _proxy_summary(case_report: dict[str, Any]) -> dict[str, Any]:
    rows = (
        case_report.get("current_sharing_diagnostics", {})
        .get("proxy_rows", [])
    )
    vals = [
        float(r.get("soc_based_current_sharing_resistance_proxy_ohm"))
        for r in rows
        if isinstance(r.get("soc_based_current_sharing_resistance_proxy_ohm"), (int, float))
    ]
    if not vals:
        return {
            "metric": PROXY_LABEL,
            "classification": "proxy",
            "available": False,
            "first": None,
            "last": None,
            "delta": None,
            "count": 0,
        }

    return {
        "metric": PROXY_LABEL,
        "classification": "proxy",
        "available": True,
        "first": vals[0],
        "last": vals[-1],
        "delta": vals[-1] - vals[0],
        "count": len(vals),
    }


def main() -> None:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts/output") / f"pybamm_degradation_diagnostics_smoke_10cycles_{ts}"
    out_dir.mkdir(parents=True, exist_ok=True)

    sim_config = SimulationConfig(
        charge_voltage_target_v=4.20,
        cv_entry_v_per_cell=4.20,
        safety_max_cell_v=4.25,
        discharge_voltage_cutoff_v=2.50,
        cv_safety_timeout_s=1800.0,
    )

    aging_on_case = _run_case(aging_on=True, out_root=out_dir, sim_config=sim_config)
    aging_off_case = _run_case(aging_on=False, out_root=out_dir, sim_config=sim_config)

    on_report = aging_on_case["report"]
    off_report = aging_off_case["report"]

    on_vars = _index_keyword_variables(on_report)
    off_vars = _index_keyword_variables(off_report)
    all_keys = sorted(set(on_vars.keys()) | set(off_vars.keys()), key=lambda x: (x[0], x[1]))

    availability_rows: list[dict[str, Any]] = []
    for cell_name, var_name in all_keys:
        on_payload = on_vars.get((cell_name, var_name), {})
        off_payload = off_vars.get((cell_name, var_name), {})
        availability_rows.append(
            {
                "cell": cell_name,
                "variable_name": var_name,
                "units": on_payload.get("units") or off_payload.get("units"),
                "aging_on_first": on_payload.get("initial"),
                "aging_on_last": on_payload.get("final"),
                "aging_on_delta": on_payload.get("delta"),
                "aging_off_first": off_payload.get("initial"),
                "aging_off_last": off_payload.get("final"),
                "aging_off_delta": off_payload.get("delta"),
                "available_in_aging_on": bool(on_payload.get("available")),
                "available_in_aging_off": bool(off_payload.get("available")),
                "classification": "direct",
            }
        )

    proxy_on = _proxy_summary(on_report)
    proxy_off = _proxy_summary(off_report)

    summary = {
        "metadata": {
            "search_terms": SEARCH_TERMS,
            "proxy_label": PROXY_LABEL,
            "proxy_disclaimer": PROXY_DISCLAIMER,
            "expected_classification": {
                "get_resistance_proxy": "proxy",
                "pybamm_keyword_variables": "direct",
            },
        },
        "aging_on_case": {
            "runtime_wall_s": aging_on_case["runtime_wall_s"],
            "completed_full_cycles": aging_on_case["completed_full_cycles"],
            "requested_full_cycles": aging_on_case["requested_full_cycles"],
            "stop_reason": aging_on_case["stop_reason"],
            "report_paths": aging_on_case["report_paths"],
            "current_sharing_proxy_trend": proxy_on,
        },
        "aging_off_case": {
            "runtime_wall_s": aging_off_case["runtime_wall_s"],
            "completed_full_cycles": aging_off_case["completed_full_cycles"],
            "requested_full_cycles": aging_off_case["requested_full_cycles"],
            "stop_reason": aging_off_case["stop_reason"],
            "report_paths": aging_off_case["report_paths"],
            "current_sharing_proxy_trend": proxy_off,
        },
        "pybamm_variable_availability_rows": availability_rows,
        "metric_classification": {
            PROXY_LABEL: "proxy",
            "PyBaMM keyword-matched solution variables": "direct",
        },
    }

    json_path = out_dir / "aging_on_off_pybamm_variable_availability_report.json"
    json_path.write_text(json.dumps(summary, indent=2))

    csv_path = out_dir / "aging_on_off_pybamm_variable_availability_report.csv"
    with csv_path.open("w", newline="") as fp:
        fieldnames = [
            "cell",
            "variable_name",
            "units",
            "aging_on_first",
            "aging_on_last",
            "aging_on_delta",
            "aging_off_first",
            "aging_off_last",
            "aging_off_delta",
            "available_in_aging_on",
            "available_in_aging_off",
            "classification",
        ]
        writer = csv.DictWriter(fp, fieldnames=fieldnames)
        writer.writeheader()
        for row in availability_rows:
            writer.writerow({k: row.get(k) for k in fieldnames})

    md_lines = [
        "# PyBaMM Degradation Diagnostics Smoke (10 cycles, Aging ON/OFF)",
        "",
        f"- Proxy metric: {PROXY_LABEL}",
        f"- Disclaimer: {PROXY_DISCLAIMER}",
        "- Classification: proxy metric is `proxy`; keyword-matched PyBaMM solution variables are `direct` candidate diagnostics.",
        "",
        "## Current-Sharing Proxy Trend",
        "",
        f"- Aging ON: first={proxy_on.get('first')} last={proxy_on.get('last')} delta={proxy_on.get('delta')} count={proxy_on.get('count')} classification={proxy_on.get('classification')}",
        f"- Aging OFF: first={proxy_off.get('first')} last={proxy_off.get('last')} delta={proxy_off.get('delta')} count={proxy_off.get('count')} classification={proxy_off.get('classification')}",
        "",
        "## PyBaMM Variable Availability Report",
        "",
        "| Cell | Variable | Units | ON First | ON Last | ON Delta | OFF First | OFF Last | OFF Delta | Available ON | Available OFF | Classification |",
        "|------|----------|-------|----------|---------|----------|-----------|----------|-----------|--------------|---------------|----------------|",
    ]
    for row in availability_rows:
        md_lines.append(
            f"| {row.get('cell')} | {row.get('variable_name')} | {row.get('units') or 'N/A'} | "
            f"{row.get('aging_on_first')} | {row.get('aging_on_last')} | {row.get('aging_on_delta')} | "
            f"{row.get('aging_off_first')} | {row.get('aging_off_last')} | {row.get('aging_off_delta')} | "
            f"{row.get('available_in_aging_on')} | {row.get('available_in_aging_off')} | {row.get('classification')} |"
        )

    md_path = out_dir / "aging_on_off_pybamm_variable_availability_report.md"
    md_path.write_text("\n".join(md_lines))

    print(f"OUTPUT_DIR={out_dir}")
    print(f"SUMMARY_JSON={json_path}")
    print(f"SUMMARY_CSV={csv_path}")
    print(f"SUMMARY_MD={md_path}")
    print(f"AGING_ON_FULL_CYCLES={aging_on_case['completed_full_cycles']}/{aging_on_case['requested_full_cycles']}")
    print(f"AGING_OFF_FULL_CYCLES={aging_off_case['completed_full_cycles']}/{aging_off_case['requested_full_cycles']}")


if __name__ == "__main__":
    main()
