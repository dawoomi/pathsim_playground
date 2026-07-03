from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import pybamm

from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from pathsim import Connection
from pybamm_cell_model import PyBaMMCellModel
from simulation_engine import SimulationConfig, run_simulation


@dataclass
class DegradationTrace:
    lli_pct: list[float] = field(default_factory=list)
    lam_neg_pct: list[float] = field(default_factory=list)
    lam_pos_pct: list[float] = field(default_factory=list)
    resistance_ohm: list[float] = field(default_factory=list)


class InstrumentedPyBaMMCellModel(PyBaMMCellModel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.degradation_trace = DegradationTrace()

    def _safe_var(self, key: str) -> float:
        try:
            return float(self._solution[key].entries[-1])
        except Exception:
            return float("nan")

    def _record_degradation(self) -> None:
        if self._solution is None:
            return
        self.degradation_trace.lli_pct.append(self._safe_var("Loss of lithium inventory [%]"))
        self.degradation_trace.lam_neg_pct.append(self._safe_var("Loss of active material in negative electrode [%]"))
        self.degradation_trace.lam_pos_pct.append(self._safe_var("Loss of active material in positive electrode [%]"))
        self.degradation_trace.resistance_ohm.append(self._safe_var("Resistance [Ohm]"))

    def update(self, current: float, dt: float) -> None:
        super().update(current, dt)
        self._record_degradation()


def _reconfigure_with_degradation(cell: InstrumentedPyBaMMCellModel, options: dict) -> None:
    model = pybamm.lithium_ion.DFN(options=options)
    params = pybamm.ParameterValues(cell.parameter_set)
    params.update(
        {"Current function [A]": pybamm.InputParameter(cell._current_input_name)},
        check_already_exists=False,
    )
    if cell.parameter_overrides:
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


def _build_trace_frame(result, cell_a, cell_b) -> pd.DataFrame:
    n = len(result.time_trace)
    return pd.DataFrame(
        {
            "time_s": result.time_trace,
            "cycle_index": result.cycle_index_trace,
            "ia_a": result.ia_trace,
            "ib_a": result.ib_trace,
            "i_pack_a": [a + b for a, b in zip(result.ia_trace, result.ib_trace)],
            "i_avg_abs_a": [abs((a + b) / 2.0) for a, b in zip(result.ia_trace, result.ib_trace)],
            "va_v": result.va_trace,
            "vb_v": result.vb_trace,
            "v_avg_v": [(a + b) / 2.0 for a, b in zip(result.va_trace, result.vb_trace)],
            "soc_a_pct": result.soc_a_trace,
            "soc_b_pct": result.soc_b_trace,
            "lli_a_pct": cell_a.degradation_trace.lli_pct[:n],
            "lli_b_pct": cell_b.degradation_trace.lli_pct[:n],
            "lam_neg_a_pct": cell_a.degradation_trace.lam_neg_pct[:n],
            "lam_neg_b_pct": cell_b.degradation_trace.lam_neg_pct[:n],
            "lam_pos_a_pct": cell_a.degradation_trace.lam_pos_pct[:n],
            "lam_pos_b_pct": cell_b.degradation_trace.lam_pos_pct[:n],
            "resistance_a_ohm": cell_a.degradation_trace.resistance_ohm[:n],
            "resistance_b_ohm": cell_b.degradation_trace.resistance_ohm[:n],
        }
    )


def _plot_charge_current_near_termination(trace_df: pd.DataFrame, cycle_idx: int, out_png: Path) -> None:
    cdf = trace_df[trace_df["cycle_index"] == cycle_idx].copy()
    if cdf.empty:
        return
    cdf["t_rel_s"] = cdf["time_s"] - float(cdf["time_s"].iloc[0])

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(cdf["t_rel_s"], cdf["i_pack_a"], label="Pack current [A]")
    ax.plot(cdf["t_rel_s"], cdf["i_avg_abs_a"], label="Avg cell |I| [A]")
    ax.axhline(0.3, color="tab:red", linestyle="--", label="Taper threshold 0.3A")
    ax.set_title(f"Charge Current vs Time Near Termination (Cycle {cycle_idx})")
    ax.set_xlabel("Time in cycle [s]")
    ax.set_ylabel("Current [A]")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def _plot_cell_voltage_near_termination(trace_df: pd.DataFrame, cycle_idx: int, out_png: Path) -> None:
    cdf = trace_df[trace_df["cycle_index"] == cycle_idx].copy()
    if cdf.empty:
        return
    cdf["t_rel_s"] = cdf["time_s"] - float(cdf["time_s"].iloc[0])

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(cdf["t_rel_s"], cdf["va_v"], label="Va")
    ax.plot(cdf["t_rel_s"], cdf["vb_v"], label="Vb")
    ax.plot(cdf["t_rel_s"], cdf["v_avg_v"], label="Vavg", linewidth=2)
    ax.axhline(4.20, color="tab:red", linestyle="--", label="CV entry target 4.20V")
    ax.set_title(f"Cell Voltages vs Time Near Termination (Cycle {cycle_idx})")
    ax.set_xlabel("Time in cycle [s]")
    ax.set_ylabel("Voltage [V]")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def _plot_taper_progression(trace_df: pd.DataFrame, early_cycle: int, late_cycle: int, out_png: Path) -> None:
    e = trace_df[trace_df["cycle_index"] == early_cycle].copy()
    l = trace_df[trace_df["cycle_index"] == late_cycle].copy()
    if e.empty or l.empty:
        return
    # Focus on tail where taper/termination behavior should appear.
    e = e.tail(200).copy()
    l = l.tail(200).copy()
    e["t_rel_s"] = e["time_s"] - float(e["time_s"].iloc[0])
    l["t_rel_s"] = l["time_s"] - float(l["time_s"].iloc[0])

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(e["t_rel_s"], e["i_avg_abs_a"], label=f"Cycle {early_cycle} avg |I|")
    ax.plot(l["t_rel_s"], l["i_avg_abs_a"], label=f"Cycle {late_cycle} avg |I|")
    ax.axhline(0.3, color="tab:red", linestyle="--", label="Taper threshold 0.3A")
    ax.set_title("Taper Current Progression: Early vs Late Charge")
    ax.set_xlabel("Tail-window time [s]")
    ax.set_ylabel("Average cell |I| [A]")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def main() -> None:
    cycles = 36
    dt_s = 60.0

    sim_config = SimulationConfig(
        charge_voltage_target_v=4.20,
        cv_entry_v_per_cell=4.20,
        safety_max_cell_v=4.25,
        discharge_voltage_cutoff_v=2.50,
        cv_safety_timeout_s=1800.0,
    )

    degradation_options = {
        "SEI": ("reaction limited", "none"),
        "loss of active material": "reaction-driven",
    }
    parameter_overrides = {
        "SEI kinetic rate constant [m.s-1]": 1e-10,
        "Negative electrode reaction-driven LAM factor [m3.mol-1]": 1e-6,
        "Positive electrode reaction-driven LAM factor [m3.mol-1]": 1e-6,
    }

    t_start = time.perf_counter()

    cell_a = InstrumentedPyBaMMCellModel(
        capacity_ah=3.0,
        initial_soc_pct=99.0,
        parameter_set="Chen2020",
        parameter_overrides=parameter_overrides,
    )
    cell_b = InstrumentedPyBaMMCellModel(
        capacity_ah=2.7,
        initial_soc_pct=99.0,
        parameter_set="Chen2020",
        parameter_overrides=parameter_overrides,
    )

    _reconfigure_with_degradation(cell_a, degradation_options)
    _reconfigure_with_degradation(cell_b, degradation_options)

    src = CurrentSource(current=2.0)
    pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b, current_sharing_source="Placeholder Resistance")

    result = run_simulation(
        blocks=[src, pack],
        connections=[Connection(src[0], pack[0])],
        current_source=src,
        parallel_pack=pack,
        dt=dt_s,
        simulation_mode="Full Cycle Mode",
        sim_duration=None,
        max_cycle_time=72000.0,
        pack_current=2.0,
        cycle_count=cycles,
        alternate_charge_discharge=True,
        soc_lower_bound=0.0,
        soc_upper_bound=100.0,
        discharge_voltage_only=True,
        charge_voltage_only=True,
        sim_config=sim_config,
    )

    runtime_wall_s = time.perf_counter() - t_start

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts/output") / f"late_cycle_charge_termination_analysis_{ts}"
    out_dir.mkdir(parents=True, exist_ok=True)

    trace_df = _build_trace_frame(result, cell_a, cell_b)
    trace_df.to_csv(out_dir / "trace_with_currents.csv", index=False)

    cycle_summary_df = pd.DataFrame(result.cycle_summaries)
    cycle_summary_df.to_csv(out_dir / "cycle_summary.csv", index=False)

    charge_cycles = cycle_summary_df[cycle_summary_df["direction"] == "Charge"]["cycle_index"].tolist()
    early_charge_cycle = charge_cycles[0] if charge_cycles else 2
    late_charge_cycle = charge_cycles[-1] if charge_cycles else max(result.cycle_index_trace)

    _plot_charge_current_near_termination(trace_df, late_charge_cycle, out_dir / "charge_current_vs_time_near_termination.png")
    _plot_cell_voltage_near_termination(trace_df, late_charge_cycle, out_dir / "cell_voltages_vs_time_near_termination.png")
    _plot_taper_progression(trace_df, early_charge_cycle, late_charge_cycle, out_dir / "taper_current_progression_early_vs_late.png")

    late_df = trace_df[trace_df["cycle_index"] == late_charge_cycle].copy()
    early_df = trace_df[trace_df["cycle_index"] == early_charge_cycle].copy()
    late_vmax = late_df[["va_v", "vb_v"]].max(axis=1) if not late_df.empty else pd.Series(dtype=float)
    early_vmax = early_df[["va_v", "vb_v"]].max(axis=1) if not early_df.empty else pd.Series(dtype=float)

    taper_threshold = 0.1 * 3.0
    diagnostics = {
        "runtime_wall_s": runtime_wall_s,
        "cycles_completed": result.completed_cycles,
        "stop_reason": result.stop_reason,
        "early_charge_cycle": early_charge_cycle,
        "late_charge_cycle": late_charge_cycle,
        "cv_entry_threshold_v": sim_config.cv_entry_v_per_cell,
        "cv_taper_threshold_a": taper_threshold,
        "cv_timeout_s": sim_config.cv_safety_timeout_s,
        "early_cycle": {
            "max_vmax_v": None if early_vmax.empty else float(early_vmax.max()),
            "min_i_avg_abs_a": None if early_df.empty else float(early_df["i_avg_abs_a"].min()),
            "termination_reason": next((r for r in result.cycle_reasons if f"Cycle {early_charge_cycle} (Charge)" in r), None),
        },
        "late_cycle": {
            "max_vmax_v": None if late_vmax.empty else float(late_vmax.max()),
            "min_i_avg_abs_a": None if late_df.empty else float(late_df["i_avg_abs_a"].min()),
            "duration_s": None if late_df.empty else float(late_df["time_s"].iloc[-1] - late_df["time_s"].iloc[0]),
            "termination_reason": next((r for r in result.cycle_reasons if f"Cycle {late_charge_cycle} (Charge)" in r), None),
            "cv_entry_reached": bool((not late_vmax.empty) and float(late_vmax.max()) >= sim_config.cv_entry_v_per_cell),
            "cv_entry_margin_v": None if late_vmax.empty else float(float(late_vmax.max()) - sim_config.cv_entry_v_per_cell),
            "taper_reached": bool((not late_df.empty) and float(late_df["i_avg_abs_a"].min()) <= taper_threshold),
        },
        "artifacts": {
            "trace_with_currents_csv": str(out_dir / "trace_with_currents.csv"),
            "cycle_summary_csv": str(out_dir / "cycle_summary.csv"),
            "charge_current_vs_time_near_termination_png": str(out_dir / "charge_current_vs_time_near_termination.png"),
            "cell_voltages_vs_time_near_termination_png": str(out_dir / "cell_voltages_vs_time_near_termination.png"),
            "taper_current_progression_early_vs_late_png": str(out_dir / "taper_current_progression_early_vs_late.png"),
        },
    }

    with (out_dir / "analysis_report.json").open("w") as fp:
        json.dump(diagnostics, fp, indent=2)

    with (out_dir / "cv_timeout_trigger_reason.txt").open("w") as fp:
        fp.write("Late-cycle charge termination analysis\n")
        fp.write(f"cycles_completed={result.completed_cycles}\n")
        fp.write(f"stop_reason={result.stop_reason}\n")
        fp.write(f"early_charge_cycle={early_charge_cycle}\n")
        fp.write(f"late_charge_cycle={late_charge_cycle}\n")
        fp.write(f"cv_entry_threshold_v={sim_config.cv_entry_v_per_cell}\n")
        fp.write(f"late_max_vmax_v={None if late_vmax.empty else float(late_vmax.max()):.15f}\n")
        fp.write(f"late_cv_entry_margin_v={None if late_vmax.empty else float(float(late_vmax.max()) - sim_config.cv_entry_v_per_cell):.15e}\n")
        fp.write(f"taper_threshold_a={taper_threshold:.6f}\n")
        fp.write(f"late_min_i_avg_abs_a={None if late_df.empty else float(late_df['i_avg_abs_a'].min()):.6f}\n")
        fp.write("\n")
        fp.write("Interpretation:\n")
        fp.write("Late-cycle stall occurs when charge cycle does not satisfy CV-entry condition (v_max >= 4.20) due to floating-point-near-threshold behavior,\n")
        fp.write("so cv termination logic is not entered and cycle can run until max_cycle_time.\n")

    comparison_rows = []
    for c in [early_charge_cycle, late_charge_cycle]:
        cdf = trace_df[trace_df["cycle_index"] == c].copy()
        if cdf.empty:
            continue
        vmax = cdf[["va_v", "vb_v"]].max(axis=1)
        comparison_rows.append(
            {
                "charge_cycle_index": c,
                "duration_s": float(cdf["time_s"].iloc[-1] - cdf["time_s"].iloc[0]),
                "vmax_max_v": float(vmax.max()),
                "i_avg_abs_min_a": float(cdf["i_avg_abs_a"].min()),
                "end_va_v": float(cdf["va_v"].iloc[-1]),
                "end_vb_v": float(cdf["vb_v"].iloc[-1]),
                "termination_reason": next((r for r in result.cycle_reasons if f"Cycle {c} (Charge)" in r), ""),
            }
        )

    pd.DataFrame(comparison_rows).to_csv(out_dir / "early_vs_late_charge_termination_comparison.csv", index=False)

    print(f"OUTPUT_DIR={out_dir}")
    print(f"CYCLES_COMPLETED={result.completed_cycles}")
    print(f"STOP_REASON={result.stop_reason}")
    print(f"EARLY_CHARGE_CYCLE={early_charge_cycle}")
    print(f"LATE_CHARGE_CYCLE={late_charge_cycle}")
    if not late_vmax.empty:
        print(f"LATE_MAX_VMAX={float(late_vmax.max()):.15f}")
        print(f"LATE_CV_MARGIN={float(float(late_vmax.max()) - sim_config.cv_entry_v_per_cell):.15e}")
    if not late_df.empty:
        print(f"LATE_MIN_I_AVG_ABS={float(late_df['i_avg_abs_a'].min()):.6f}")
    print(f"REPORT_JSON={out_dir / 'analysis_report.json'}")


if __name__ == "__main__":
    main()
