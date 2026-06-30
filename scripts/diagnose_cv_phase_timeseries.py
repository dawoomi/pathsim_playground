#!/usr/bin/env python3
"""Focused CV-phase diagnostic for current patched production code.

No production code modifications.
Outputs CV-only timeseries CSV and summary text/json.
"""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path

import pybamm
import simulation_engine as se
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from pathsim import Connection
from pybamm_cell_model import PyBaMMCellModel


def _fmt(v: float) -> str:
    return f"{v:.6f}"


def _reconstruct_cv_command(va: float, vb: float, cc_current_magnitude: float) -> tuple[float, float, float, float]:
    """Reconstruct controller-side CV command from production formulas.

    Returns:
    - voltage_error
    - ratio
    - i_cv_commanded (pack-level before per-cell limit)
    - i_cv_adjusted (pack-level after per-cell limit)

    Notes:
    - Uses the same equations as simulation_engine._calculate_cv_charge_current and
      simulation_engine._calculate_per_cell_cv_currents.
    - For this 2-cell symmetric pack, nominal split is i_cv_commanded/2 per cell.
    """
    v_avg = 0.5 * (va + vb)
    voltage_error = se.CHARGE_VOLTAGE_TARGET - v_avg
    voltage_window = max(1e-12, se._CHARGE_CV_PER_CELL_MARGIN_V)
    ratio = voltage_error / voltage_window

    if ratio <= 0.0:
        i_cv_commanded = 0.0
    else:
        i_cv_commanded = abs(cc_current_magnitude) * min(1.0, ratio)
    i_cv_commanded = max(i_cv_commanded, se._CHARGE_CV_MIN_CURRENT_A)

    # Symmetric nominal split for two identical cells in this diagnostic scenario.
    i_a_nominal = 0.5 * i_cv_commanded
    i_b_nominal = 0.5 * i_cv_commanded
    per_cell_state = {}  # Initialize state for hysteresis tracking (Slice 2)
    i_a_adjusted, i_b_adjusted, _ = se._calculate_per_cell_cv_currents(
        va,
        vb,
        i_a_nominal,
        i_b_nominal,
        se.CHARGE_VOLTAGE_TARGET,
        per_cell_state,
    )
    i_cv_adjusted = i_a_adjusted + i_b_adjusted

    return voltage_error, ratio, i_cv_commanded, i_cv_adjusted


def main() -> None:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts") / "output" / f"cv_phase_diag_{ts}"
    out_dir.mkdir(parents=True, exist_ok=True)

    cell_a = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")
    cell_b = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")

    pack_current = 10.0
    dt = 1.0

    current_source = CurrentSource(current=pack_current)
    pack = ParallelPackBlock(
        cell_a=cell_a,
        cell_b=cell_b,
        current_sharing_source="Placeholder Resistance",
    )
    connections = [Connection(current_source[0], pack[0])]
    blocks = [current_source, pack]

    result = se.run_simulation(
        blocks=blocks,
        connections=connections,
        current_source=current_source,
        parallel_pack=pack,
        dt=dt,
        simulation_mode="Full Cycle Mode",
        sim_duration=None,
        max_cycle_time=20000.0,
        pack_current=pack_current,
        cycle_count=2,
        alternate_charge_discharge=True,
        soc_lower_bound=0.0,
        soc_upper_bound=100.0,
    )

    charge_idxs = [i for i, c in enumerate(result.cycle_index_trace) if int(c) == 2]
    if not charge_idxs:
        raise RuntimeError("Charge cycle (#2) not reached")

    cv_start_idx = None
    for i in charge_idxs:
        va = float(result.va_trace[i])
        vb = float(result.vb_trace[i])
        v_max = max(va, vb)
        if v_max >= se.CV_ENTRY_V_PER_CELL:
            cv_start_idx = i
            break

    if cv_start_idx is None:
        raise RuntimeError("No CV phase detected in charge cycle #2")

    cv_idxs = [i for i in charge_idxs if i >= cv_start_idx]
    termination_reason = result.cycle_reasons[1] if len(result.cycle_reasons) > 1 else "N/A"

    csv_path = out_dir / "cv_phase_timeseries.csv"
    with csv_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "time_s",
                "v_a",
                "v_b",
                "v_avg",
                "v_max",
                "i_a",
                "i_b",
                "i_pack",
                "i_avg_abs",
                "mode",
                "voltage_error_vs_target",
                "voltage_error",
                "ratio",
                "i_cv_commanded",
                "i_cv_adjusted",
                "previous_cv_current",
                "current_command",
                "termination_reason",
            ]
        )

        prev_i_cv_adjusted: float | None = None
        for i in cv_idxs:
            t = float(result.time_trace[i])
            va = float(result.va_trace[i])
            vb = float(result.vb_trace[i])
            v_avg = 0.5 * (va + vb)
            v_max = max(va, vb)
            ia = float(result.ia_trace[i])
            ib = float(result.ib_trace[i])
            i_pack = ia + ib
            i_avg_abs = abs(0.5 * i_pack)
            v_err = se.CHARGE_VOLTAGE_TARGET - v_avg
            voltage_error, ratio, i_cv_commanded, i_cv_adjusted = _reconstruct_cv_command(
                va,
                vb,
                abs(pack_current),
            )
            previous_cv_current = "NA" if prev_i_cv_adjusted is None else _fmt(prev_i_cv_adjusted)

            # current_command is not stored in SimulationResult for each timestep.
            current_command = "NA"
            term = termination_reason if i == cv_idxs[-1] else ""

            writer.writerow(
                [
                    _fmt(t),
                    _fmt(va),
                    _fmt(vb),
                    _fmt(v_avg),
                    _fmt(v_max),
                    _fmt(ia),
                    _fmt(ib),
                    _fmt(i_pack),
                    _fmt(i_avg_abs),
                    "CV",
                    _fmt(v_err),
                    _fmt(voltage_error),
                    _fmt(ratio),
                    _fmt(i_cv_commanded),
                    _fmt(i_cv_adjusted),
                    previous_cv_current,
                    current_command,
                    term,
                ]
            )
            prev_i_cv_adjusted = i_cv_adjusted

    i_avg_abs_series = [abs(0.5 * (float(result.ia_trace[i]) + float(result.ib_trace[i]))) for i in cv_idxs]
    v_avg_series = [0.5 * (float(result.va_trace[i]) + float(result.vb_trace[i])) for i in cv_idxs]

    current_decreases = i_avg_abs_series[-1] < i_avg_abs_series[0]
    max_v_avg = max(v_avg_series)
    rises_to_model_upper = max_v_avg >= float(pybamm.ParameterValues("Chen2020")["Upper voltage cut-off [V]"]) - 1e-9

    summary = {
        "output_csv": str(csv_path),
        "rows_cv": len(cv_idxs),
        "cv_start_time_s": float(result.time_trace[cv_start_idx]),
        "cv_end_time_s": float(result.time_trace[cv_idxs[-1]]),
        "termination_reason": termination_reason,
        "current_magnitude_decreases_during_cv": bool(current_decreases),
        "i_avg_abs_start_a": i_avg_abs_series[0],
        "i_avg_abs_end_a": i_avg_abs_series[-1],
        "v_avg_start_v": v_avg_series[0],
        "v_avg_end_v": v_avg_series[-1],
        "v_avg_max_v": max_v_avg,
        "charge_voltage_target_v": float(se.CHARGE_VOLTAGE_TARGET),
        "model_upper_v": float(pybamm.ParameterValues("Chen2020")["Upper voltage cut-off [V]"]),
        "v_avg_controlled_near_target": bool(max_v_avg <= float(se.CHARGE_VOLTAGE_TARGET) + 0.01),
        "v_avg_rises_to_model_upper": bool(rises_to_model_upper),
        "current_command_available": False,
        "current_command_note": "SimulationResult does not store per-step current command; CSV sets current_command=NA.",
        "i_cv_command_reconstruction": "Computed from production CV equations using per-step measured voltages.",
        "i_cv_adjusted_note": "Reconstructed with production per-cell limiter under symmetric 2-cell assumption.",
    }

    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))

    print(f"CV-only CSV saved: {csv_path}")
    print(f"Summary saved: {out_dir / 'summary.json'}")
    print("\nFirst 20 CV rows:")
    with csv_path.open("r", newline="") as f:
        rows = list(csv.reader(f))
    header = rows[0]
    body = rows[1:]
    print(",".join(header))
    for r in body[:20]:
        print(",".join(r))

    print("\nLast 20 CV rows:")
    print(",".join(header))
    for r in body[-20:]:
        print(",".join(r))

    print("\nKey checks:")
    print(f"- current_magnitude_decreases_during_cv: {summary['current_magnitude_decreases_during_cv']}")
    print(f"- i_avg_abs_start_a: {summary['i_avg_abs_start_a']:.6f}")
    print(f"- i_avg_abs_end_a: {summary['i_avg_abs_end_a']:.6f}")
    print(f"- v_avg_controlled_near_target: {summary['v_avg_controlled_near_target']}")
    print(f"- v_avg_rises_to_model_upper: {summary['v_avg_rises_to_model_upper']}")
    print(f"- termination_reason: {summary['termination_reason']}")


if __name__ == "__main__":
    main()
