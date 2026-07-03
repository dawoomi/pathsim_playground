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


def _end_of_cycle_values(trace: list[float], cycle_index_trace: list[int]) -> list[float]:
    if not trace or not cycle_index_trace:
        return []
    out: list[float] = []
    max_cycle = max(int(c) for c in cycle_index_trace)
    for c in range(1, max_cycle + 1):
        idx = [i for i, x in enumerate(cycle_index_trace) if int(x) == c]
        if not idx:
            continue
        out.append(trace[idx[-1]] if idx[-1] < len(trace) else float("nan"))
    return out


def _plot_series(x, y, title: str, ylabel: str, out_png: Path, color: str = "tab:blue") -> None:
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(x, y, marker="o", color=color)
    ax.set_title(title)
    ax.set_xlabel("Cycle")
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def _plot_metric_vs_cycle(cycle_x: list[int], y_a: list[float], y_b: list[float], title: str, ylabel: str, out_png: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(cycle_x[: len(y_a)], y_a, marker="o", label="Cell A")
    ax.plot(cycle_x[: len(y_b)], y_b, marker="o", label="Cell B")
    ax.set_title(title)
    ax.set_xlabel("Cycle")
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def _plot_voltage_overlay(trace_df: pd.DataFrame, out_dir: Path, target_cycles: list[int]) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    for c in target_cycles:
        cdf = trace_df[trace_df["cycle_index"] == c].copy()
        if cdf.empty:
            continue
        t0 = float(cdf["time_s"].iloc[0])
        cdf["t_rel_s"] = cdf["time_s"] - t0
        ax.plot(cdf["t_rel_s"], cdf["v_avg_v"], label=f"Cycle {c}")

    ax.set_title("Voltage Overlay (Cycle 1 / 10 / 25 / 50)")
    ax.set_xlabel("Time in cycle [s]")
    ax.set_ylabel("Average cell voltage [V]")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "voltage_overlay_cycles_1_10_25_50.png", dpi=150)
    plt.close(fig)


def main() -> None:
    cycles = 50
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
    out_dir = Path("scripts/output") / f"full_cycle_aging_experiment_{ts}_50cycles"
    out_dir.mkdir(parents=True, exist_ok=True)

    trace_df = _build_trace_frame(result, cell_a, cell_b)
    trace_df.to_csv(out_dir / "trace_with_degradation.csv", index=False)

    cycle_summary_df = pd.DataFrame(result.cycle_summaries)
    cycle_summary_df.to_csv(out_dir / "cycle_summary.csv", index=False)

    charge_df = cycle_summary_df[cycle_summary_df["direction"] == "Charge"].copy().reset_index(drop=True)
    discharge_df = cycle_summary_df[cycle_summary_df["direction"] == "Discharge"].copy().reset_index(drop=True)
    charge_df["charge_cycle_index"] = range(1, len(charge_df) + 1)
    discharge_df["discharge_cycle_index"] = range(1, len(discharge_df) + 1)

    if not charge_df.empty:
        charge_df["end_v_pack_avg_v"] = 0.5 * (charge_df["end_va_v"] + charge_df["end_vb_v"])

    _plot_voltage_overlay(trace_df, out_dir, target_cycles=[1, 10, 25, 50])
    _plot_series(
        charge_df["charge_cycle_index"],
        charge_df["throughput_pack_ah"],
        "Charge Ah vs Cycle",
        "Charge Throughput [Ah]",
        out_dir / "charge_ah_vs_cycle.png",
    )
    _plot_series(
        discharge_df["discharge_cycle_index"],
        discharge_df["throughput_pack_ah"],
        "Discharge Ah vs Cycle",
        "Discharge Throughput [Ah]",
        out_dir / "discharge_ah_vs_cycle.png",
        color="tab:orange",
    )
    _plot_series(
        charge_df["charge_cycle_index"],
        charge_df["end_v_pack_avg_v"],
        "End-of-Charge Voltage vs Cycle",
        "End-of-Charge Voltage [V]",
        out_dir / "end_of_charge_voltage_vs_cycle.png",
        color="tab:green",
    )

    cycle_x = list(range(1, max(result.cycle_index_trace) + 1 if result.cycle_index_trace else 1))
    lli_a = _end_of_cycle_values(cell_a.degradation_trace.lli_pct, result.cycle_index_trace)
    lli_b = _end_of_cycle_values(cell_b.degradation_trace.lli_pct, result.cycle_index_trace)
    lam_neg_a = _end_of_cycle_values(cell_a.degradation_trace.lam_neg_pct, result.cycle_index_trace)
    lam_neg_b = _end_of_cycle_values(cell_b.degradation_trace.lam_neg_pct, result.cycle_index_trace)
    lam_pos_a = _end_of_cycle_values(cell_a.degradation_trace.lam_pos_pct, result.cycle_index_trace)
    lam_pos_b = _end_of_cycle_values(cell_b.degradation_trace.lam_pos_pct, result.cycle_index_trace)
    res_a = _end_of_cycle_values(cell_a.degradation_trace.resistance_ohm, result.cycle_index_trace)
    res_b = _end_of_cycle_values(cell_b.degradation_trace.resistance_ohm, result.cycle_index_trace)

    _plot_metric_vs_cycle(cycle_x, res_a, res_b, "Resistance vs Cycle", "Resistance [Ohm]", out_dir / "resistance_vs_cycle.png")
    _plot_metric_vs_cycle(cycle_x, lli_a, lli_b, "LLI vs Cycle", "LLI [%]", out_dir / "lli_vs_cycle.png")
    _plot_metric_vs_cycle(cycle_x, lam_neg_a, lam_neg_b, "LAM_neg vs Cycle", "LAM_neg [%]", out_dir / "lam_neg_vs_cycle.png")
    _plot_metric_vs_cycle(cycle_x, lam_pos_a, lam_pos_b, "LAM_pos vs Cycle", "LAM_pos [%]", out_dir / "lam_pos_vs_cycle.png")

    degradation_df = pd.DataFrame(
        {
            "cycle_index": cycle_x[: len(res_a)],
            "lli_a_pct": lli_a[: len(cycle_x)],
            "lli_b_pct": lli_b[: len(cycle_x)],
            "lam_neg_a_pct": lam_neg_a[: len(cycle_x)],
            "lam_neg_b_pct": lam_neg_b[: len(cycle_x)],
            "lam_pos_a_pct": lam_pos_a[: len(cycle_x)],
            "lam_pos_b_pct": lam_pos_b[: len(cycle_x)],
            "resistance_a_ohm": res_a[: len(cycle_x)],
            "resistance_b_ohm": res_b[: len(cycle_x)],
        }
    )
    degradation_df.to_csv(out_dir / "degradation_by_cycle.csv", index=False)

    charge_mean = float(charge_df["throughput_pack_ah"].mean()) if not charge_df.empty else None
    discharge_mean = float(discharge_df["throughput_pack_ah"].mean()) if not discharge_df.empty else None
    max_charge_v = float(charge_df[["end_va_v", "end_vb_v"]].max().max()) if not charge_df.empty else None
    normal_completion = bool(
        result.completed_cycles == cycles
        and all("Max cycle time reached" not in r for r in result.cycle_reasons)
    )

    report = {
        "runtime_wall_s": runtime_wall_s,
        "cycles_requested": cycles,
        "cycles_completed": result.completed_cycles,
        "full_cycle_count_requested": int(getattr(result, "full_cycle_count_requested", cycles)),
        "full_cycles_completed": int(getattr(result, "full_cycles_completed", result.completed_cycles // 2)),
        "event_count_requested": int(getattr(result, "event_count_requested", cycles)),
        "event_count_executed": int(getattr(result, "event_count_executed", result.completed_cycles)),
        "stop_reason": result.stop_reason,
        "cycle_reasons": result.cycle_reasons,
        "charge_voltage_target_v": sim_config.charge_voltage_target_v,
        "discharge_voltage_cutoff_v": sim_config.discharge_voltage_cutoff_v,
        "max_end_of_charge_cell_voltage_v": max_charge_v,
        "charge_ah_mean": charge_mean,
        "discharge_ah_mean": discharge_mean,
        "cycles_complete_normally": normal_completion,
        "artifacts": {
            "trace_csv": str(out_dir / "trace_with_degradation.csv"),
            "cycle_summary_csv": str(out_dir / "cycle_summary.csv"),
            "degradation_by_cycle_csv": str(out_dir / "degradation_by_cycle.csv"),
            "voltage_overlay_png": str(out_dir / "voltage_overlay_cycles_1_10_25_50.png"),
            "charge_ah_vs_cycle_png": str(out_dir / "charge_ah_vs_cycle.png"),
            "discharge_ah_vs_cycle_png": str(out_dir / "discharge_ah_vs_cycle.png"),
            "end_of_charge_voltage_vs_cycle_png": str(out_dir / "end_of_charge_voltage_vs_cycle.png"),
            "resistance_vs_cycle_png": str(out_dir / "resistance_vs_cycle.png"),
            "lli_vs_cycle_png": str(out_dir / "lli_vs_cycle.png"),
            "lam_neg_vs_cycle_png": str(out_dir / "lam_neg_vs_cycle.png"),
            "lam_pos_vs_cycle_png": str(out_dir / "lam_pos_vs_cycle.png"),
        },
    }

    with (out_dir / "report.json").open("w") as f:
        json.dump(report, f, indent=2)

    print(f"OUTPUT_DIR={out_dir}")
    print(f"CYCLES_COMPLETED={result.completed_cycles}")
    print(f"STOP_REASON={result.stop_reason}")
    print(f"RUNTIME_WALL_S={runtime_wall_s:.3f}")
    print(f"MAX_END_OF_CHARGE_CELL_V={max_charge_v}")
    print(f"CHARGE_AH_MEAN={charge_mean}")
    print(f"DISCHARGE_AH_MEAN={discharge_mean}")
    print(f"CYCLES_COMPLETE_NORMALLY={normal_completion}")
    print(f"REPORT_JSON={out_dir / 'report.json'}")


if __name__ == "__main__":
    main()
