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
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=2.7,
        initial_soc_pct=99.0,
        parameter_set="Chen2020",
        parameter_overrides=parameter_overrides,
    )

    # Rebuild models with degradation options by replacing initialized sims in-place.
    # This avoids touching application architecture while enabling a validation-only path.
    import pybamm

    def _reconfigure(cell: PyBaMMCellModel) -> None:
        model = pybamm.lithium_ion.DFN(options=degradation_options)
        params = pybamm.ParameterValues(cell.parameter_set)
        params.update({"Current function [A]": pybamm.InputParameter(cell._current_input_name)}, check_already_exists=False)
        params.update(cell.parameter_overrides, check_already_exists=False)
        cell._sim = pybamm.Simulation(model, parameter_values=params)
        cell._solution = cell._sim.solve(
            [0.0, 1e-9],
            inputs={cell._current_input_name: 0.0},
            initial_soc=cell._initial_soc_fraction,
        )
        cell._voltage_v = cell._extract_voltage(cell._solution)
        cell.soc_pct = cell._extract_soc_from_solution(cell._solution)
        cell._pybamm_enabled = True

    _reconfigure(cell_a)
    _reconfigure(cell_b)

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
        cycle_count=4,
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

    cycle_rows = result.cycle_summaries
    if cycle_rows:
        fcc_vals = [row.get("fcc_estimate_pack_ah") for row in cycle_rows if row.get("fcc_estimate_pack_ah") is not None]
        soh_vals = [row.get("soh_pack_pct") for row in cycle_rows if row.get("soh_pack_pct") is not None]
        report["checks"] = {
            "fcc_changes_across_cycles": bool(len(set(round(v, 10) for v in fcc_vals)) > 1),
            "soh_changes_across_cycles": bool(len(set(round(v, 10) for v in soh_vals)) > 1),
            "aging_summary_captures_cycle_count": result.aging_summary.get("cycle_count") == len(cycle_rows),
            "runtime_stable_completed_all_cycles": int(result.completed_cycles) == 4,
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
