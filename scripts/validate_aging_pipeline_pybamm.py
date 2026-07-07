from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path

from pathsim import Connection
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from simulation_engine import run_simulation
from pybamm_cell_model import PyBaMMCellModel


def _safe_last(solution, key: str):
    try:
        return float(solution[key].entries[-1])
    except Exception:
        return None


def main() -> None:
    degradation_options = {
        "SEI": ("reaction limited", "none"),
        "loss of active material": "reaction-driven",
    }
    parameter_overrides = {
        # Accelerate observable degradation for short validation runs.
        "SEI kinetic rate constant [m.s-1]": 1e-10,
        "Negative electrode reaction-driven LAM factor [m3.mol-1]": 1e-6,
        "Positive electrode reaction-driven LAM factor [m3.mol-1]": 1e-6,
    }

    start_wall = time.perf_counter()

    cell_a = PyBaMMCellModel(
        capacity_ah=3.0,
        initial_soc_pct=99.0,
        parameter_set="Chen2020",
        parameter_overrides=parameter_overrides,
        model_options=degradation_options,
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=2.7,
        initial_soc_pct=99.0,
        parameter_set="Chen2020",
        parameter_overrides=parameter_overrides,
        model_options=degradation_options,
    )

    src = CurrentSource(current=2.0)
    pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b, current_sharing_source='Placeholder Resistance')

    result = run_simulation(
        blocks=[src, pack],
        connections=[Connection(src[0], pack[0])],
        current_source=src,
        parallel_pack=pack,
        dt=60.0,
        simulation_mode='Full Cycle Mode',
        sim_duration=None,
        max_cycle_time=24000.0,
        pack_current=2.0,
        cycle_count=3,
        alternate_charge_discharge=True,
        soc_lower_bound=10.0,
        soc_upper_bound=90.0,
    )

    wall_s = time.perf_counter() - start_wall

    solution_a = cell_a._solution
    solution_b = cell_b._solution

    degradation_snapshot = {
        "cell_a": {
            "lli_pct": _safe_last(solution_a, "Loss of lithium inventory [%]"),
            "lam_ne_pct": _safe_last(solution_a, "Loss of active material in negative electrode [%]"),
            "lam_pe_pct": _safe_last(solution_a, "Loss of active material in positive electrode [%]"),
            "sei_capacity_loss_ah": _safe_last(solution_a, "Loss of capacity to negative SEI [A.h]"),
            "plating_capacity_loss_ah": None,
            "resistance_ohm": _safe_last(solution_a, "Resistance [Ohm]"),
        },
        "cell_b": {
            "lli_pct": _safe_last(solution_b, "Loss of lithium inventory [%]"),
            "lam_ne_pct": _safe_last(solution_b, "Loss of active material in negative electrode [%]"),
            "lam_pe_pct": _safe_last(solution_b, "Loss of active material in positive electrode [%]"),
            "sei_capacity_loss_ah": _safe_last(solution_b, "Loss of capacity to negative SEI [A.h]"),
            "plating_capacity_loss_ah": None,
            "resistance_ohm": _safe_last(solution_b, "Resistance [Ohm]"),
        },
    }

    report = {
        "pybamm_model": {
            "class": "PyBaMMCellModel",
            "parameter_set": "Chen2020",
            "degradation_options": degradation_options,
            "parameter_overrides": parameter_overrides,
        },
        "run": {
            "requested_cycles": 4,
            "completed_cycles": int(result.completed_cycles),
            "stop_reason": result.stop_reason,
            "runtime_wall_s": wall_s,
            "cycle_summary_count": len(result.cycle_summaries),
            "aging_artifacts": result.aging_artifacts,
            "aging_summary": result.aging_summary,
        },
        "degradation_snapshot": degradation_snapshot,
        "checks": {},
    }

    diagnostics = result.aging_summary.get("degradation_diagnostics", {})
    cell_a_diag = diagnostics.get("cells", {}).get("cell_a", {}).get("variables", {})
    cell_b_diag = diagnostics.get("cells", {}).get("cell_b", {}).get("variables", {})
    full_cycle_trace = result.aging_summary.get("full_cycle_degradation_trace", [])
    resistance_growth = {
        "cell_a_r_initial_mohm": result.aging_summary.get("cell_a_r_initial_mohm"),
        "cell_a_r_final_mohm": result.aging_summary.get("cell_a_r_final_mohm"),
        "cell_b_r_initial_mohm": result.aging_summary.get("cell_b_r_initial_mohm"),
        "cell_b_r_final_mohm": result.aging_summary.get("cell_b_r_final_mohm"),
    }

    resistance_growth_valid = all(
        resistance_growth.get(k) is not None
        for k in (
            "cell_a_r_initial_mohm",
            "cell_a_r_final_mohm",
            "cell_b_r_initial_mohm",
            "cell_b_r_final_mohm",
        )
    )
    prefinal_rows = full_cycle_trace[:-1] if len(full_cycle_trace) > 1 else []
    prefinal_all_zero_without_unavailable = bool(prefinal_rows) and all(
        (row.get("resistance_ohm") == 0.0)
        and (row.get("resistance_ohm_unavailable_reason") in (None, ""))
        for row in prefinal_rows
    )

    cycle_rows = result.cycle_summaries
    if cycle_rows:
        fcc_vals = [row.get("fcc_estimate_pack_ah") for row in cycle_rows if row.get("fcc_estimate_pack_ah") is not None]
        soh_vals = [row.get("soh_pack_pct") for row in cycle_rows if row.get("soh_pack_pct") is not None]
        report["checks"] = {
            "fcc_changes_across_cycles": bool(len(set(round(v, 10) for v in fcc_vals)) > 1),
            "soh_changes_across_cycles": bool(len(set(round(v, 10) for v in soh_vals)) > 1),
            "aging_summary_captures_cycle_count": result.aging_summary.get("cycle_count") == len(cycle_rows),
            "runtime_stable_completed_all_cycles": int(result.full_cycles_completed) == 4,
            "diagnostics_has_lli_field": "Loss of lithium inventory [%]" in cell_a_diag,
            "diagnostics_has_lam_field": "Loss of active material in negative electrode [%]" in cell_a_diag,
            "diagnostics_has_sei_field": "Loss of capacity to negative SEI [A.h]" in cell_a_diag,
            "diagnostics_has_resistance_field": "Resistance [Ohm]" in cell_a_diag,
            "cell_a_resistance_summary_present": "cell_a_r_initial_mohm" in result.aging_summary,
            "cell_b_resistance_summary_present": "cell_b_r_initial_mohm" in result.aging_summary,
            "nominal_sources_explicit": all(
                row.get("fcc_estimate_source") == "nominal_derived"
                and row.get("soh_estimate_source") == "nominal_derived"
                for row in cycle_rows
            ),
            "physical_soh_marked_unavailable": result.aging_summary.get("physical_soh_tracking_available") is False,
            "resistance_trace_not_all_zero_prefinal_when_growth_valid": (
                (not resistance_growth_valid) or (not prefinal_all_zero_without_unavailable)
            ),
        }

    report["aging_summary_degradation_diagnostics"] = diagnostics
    report["aging_summary_resistance_fields"] = {
        "cell_a_r_initial_mohm": result.aging_summary.get("cell_a_r_initial_mohm"),
        "cell_a_r_final_mohm": result.aging_summary.get("cell_a_r_final_mohm"),
        "cell_a_r_source_variable": result.aging_summary.get("cell_a_r_source_variable"),
        "cell_a_r_unavailable_reason": result.aging_summary.get("cell_a_r_unavailable_reason"),
        "cell_b_r_initial_mohm": result.aging_summary.get("cell_b_r_initial_mohm"),
        "cell_b_r_final_mohm": result.aging_summary.get("cell_b_r_final_mohm"),
        "cell_b_r_source_variable": result.aging_summary.get("cell_b_r_source_variable"),
        "cell_b_r_unavailable_reason": result.aging_summary.get("cell_b_r_unavailable_reason"),
    }
    report["aging_summary_full_cycle_trace_preview"] = full_cycle_trace

    lli_summary = result.aging_summary.get("degradation_trend_summary", {}).get("lli_pct", {})
    lli_abs = lli_summary.get("final_value")
    lli_delta = lli_summary.get("absolute_delta")
    lli_scale_note = "Insufficient LLI trend data"
    if isinstance(lli_abs, (int, float)) and isinstance(lli_delta, (int, float)):
        abs_mag = abs(float(lli_abs))
        delta_mag = abs(float(lli_delta))
        if abs_mag > 0 and delta_mag > 0:
            ratio = delta_mag / abs_mag
            lli_scale_note = (
                f"LLI absolute magnitude ({abs_mag:.6g}) and cycle-accumulated change ({delta_mag:.6g}) are on different scales; "
                f"delta/absolute={ratio:.3e}. Small deltas (e.g., ~1e-11) with absolute ~1e-3 are expected and do not imply reset."
            )
        elif abs_mag > 0 and delta_mag == 0:
            lli_scale_note = (
                f"LLI absolute magnitude is {abs_mag:.6g} while observed run-level delta is 0.0. This indicates extremely weak aging over this short run, not necessarily state reset."
            )

    report["consistency_checks"] = {
        "lli_scale_consistency_note": lli_scale_note,
        "resistance_variable_note": result.aging_summary.get("resistance_variable_note"),
    }

    out_dir = Path("scripts/output") / f"pybamm_aging_validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / "report.json"
    out_json.write_text(json.dumps(report, indent=2))

    print(f"REPORT_JSON={out_json}")
    print(f"RUNTIME_WALL_S={wall_s:.3f}")
    print(f"COMPLETED_CYCLES={result.completed_cycles}")
    print(f"STOP_REASON={result.stop_reason}")
    print(f"CHECKS={report['checks']}")
    print(f"AGING_ARTIFACTS={result.aging_artifacts}")
    print(f"DEGRADATION_SNAPSHOT={degradation_snapshot}")


if __name__ == '__main__':
    main()
