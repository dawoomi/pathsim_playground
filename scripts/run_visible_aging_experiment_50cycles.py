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
from simulation_engine import run_simulation


@dataclass
class DegradationTrace:
    lli_pct: list[float] = field(default_factory=list)
    lam_neg_pct: list[float] = field(default_factory=list)
    lam_pos_pct: list[float] = field(default_factory=list)
    sei_capacity_loss_ah: list[float] = field(default_factory=list)
    resistance_ohm: list[float] = field(default_factory=list)


class InstrumentedPyBaMMCellModel(PyBaMMCellModel):
    """Validation-only PyBaMM model that records degradation variables each step."""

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
        self.degradation_trace.sei_capacity_loss_ah.append(self._safe_var("Loss of capacity to negative SEI [A.h]"))
        self.degradation_trace.resistance_ohm.append(self._safe_var("Resistance [Ohm]"))

    def update(self, current: float, dt: float) -> None:
        super().update(current, dt)
        self._record_degradation()


def _reconfigure_with_degradation(cell: InstrumentedPyBaMMCellModel, options: dict) -> None:
    """Rebuild DFN with degradation options for experiment-only workflow."""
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
            "sei_loss_a_ah": cell_a.degradation_trace.sei_capacity_loss_ah[:n],
            "sei_loss_b_ah": cell_b.degradation_trace.sei_capacity_loss_ah[:n],
            "resistance_a_ohm": cell_a.degradation_trace.resistance_ohm[:n],
            "resistance_b_ohm": cell_b.degradation_trace.resistance_ohm[:n],
        }
    )


def _plot_cycle_voltage_overlays(trace_df: pd.DataFrame, out_dir: Path, target_cycles: list[int]) -> None:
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


def main() -> None:
    cycles = 50
    dt_s = 60.0

    degradation_options = {
        "SEI": ("reaction limited", "none"),
        "loss of active material": "reaction-driven",
    }
    parameter_overrides = {
        # Accelerated for visible trend in finite runtime.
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
        max_cycle_time=24000.0,
        pack_current=2.0,
        cycle_count=cycles,
        alternate_charge_discharge=True,
        soc_lower_bound=10.0,
        soc_upper_bound=90.0,
    )

    runtime_wall_s = time.perf_counter() - t_start

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts/output") / f"visible_aging_experiment_{ts}_50cycles"
    out_dir.mkdir(parents=True, exist_ok=True)

    trace_df = _build_trace_frame(result, cell_a, cell_b)
    trace_csv = out_dir / "trace_with_degradation.csv"
    trace_df.to_csv(trace_csv, index=False)

    cycle_summary_df = pd.DataFrame(result.cycle_summaries)
    cycle_summary_csv = out_dir / "cycle_summary.csv"
    cycle_summary_df.to_csv(cycle_summary_csv, index=False)

    cycle_x = list(range(1, max(result.cycle_index_trace) + 1 if result.cycle_index_trace else 1))
    lli_a = _end_of_cycle_values(cell_a.degradation_trace.lli_pct, result.cycle_index_trace)
    lli_b = _end_of_cycle_values(cell_b.degradation_trace.lli_pct, result.cycle_index_trace)
    lam_neg_a = _end_of_cycle_values(cell_a.degradation_trace.lam_neg_pct, result.cycle_index_trace)
    lam_neg_b = _end_of_cycle_values(cell_b.degradation_trace.lam_neg_pct, result.cycle_index_trace)
    lam_pos_a = _end_of_cycle_values(cell_a.degradation_trace.lam_pos_pct, result.cycle_index_trace)
    lam_pos_b = _end_of_cycle_values(cell_b.degradation_trace.lam_pos_pct, result.cycle_index_trace)
    res_a = _end_of_cycle_values(cell_a.degradation_trace.resistance_ohm, result.cycle_index_trace)
    res_b = _end_of_cycle_values(cell_b.degradation_trace.resistance_ohm, result.cycle_index_trace)

    # 1) Cycle 1/10/25/50 voltage overlays
    _plot_cycle_voltage_overlays(trace_df, out_dir, target_cycles=[1, 10, 25, 50])

    # 2) Resistance vs cycle
    _plot_metric_vs_cycle(cycle_x, res_a, res_b, "Resistance vs Cycle", "Resistance [Ohm]", out_dir / "resistance_vs_cycle.png")

    # 3) LLI vs cycle
    _plot_metric_vs_cycle(cycle_x, lli_a, lli_b, "LLI vs Cycle", "LLI [%]", out_dir / "lli_vs_cycle.png")

    # 4) LAM_neg vs cycle
    _plot_metric_vs_cycle(cycle_x, lam_neg_a, lam_neg_b, "LAM_neg vs Cycle", "LAM_neg [%]", out_dir / "lam_neg_vs_cycle.png")

    # 5) LAM_pos vs cycle
    _plot_metric_vs_cycle(cycle_x, lam_pos_a, lam_pos_b, "LAM_pos vs Cycle", "LAM_pos [%]", out_dir / "lam_pos_vs_cycle.png")

    # 6) Throughput Ah vs cycle
    fig_t, ax_t = plt.subplots(figsize=(8, 4))
    if not cycle_summary_df.empty and "throughput_pack_ah" in cycle_summary_df.columns:
        ax_t.plot(cycle_summary_df["cycle_index"], cycle_summary_df["throughput_pack_ah"], marker="o")
    ax_t.set_title("Capacity Throughput vs Cycle")
    ax_t.set_xlabel("Cycle")
    ax_t.set_ylabel("Throughput [Ah]")
    ax_t.grid(True, alpha=0.3)
    fig_t.tight_layout()
    fig_t.savefig(out_dir / "throughput_ah_vs_cycle.png", dpi=150)
    plt.close(fig_t)

    # 7) End-of-cycle SOC trends
    fig_s, ax_s = plt.subplots(figsize=(8, 4))
    if not cycle_summary_df.empty:
        ax_s.plot(cycle_summary_df["cycle_index"], cycle_summary_df["end_soc_a_pct"], marker="o", label="End SOC A")
        ax_s.plot(cycle_summary_df["cycle_index"], cycle_summary_df["end_soc_b_pct"], marker="o", label="End SOC B")
    ax_s.set_title("End-of-Cycle SOC Trends")
    ax_s.set_xlabel("Cycle")
    ax_s.set_ylabel("SOC [%]")
    ax_s.grid(True, alpha=0.3)
    ax_s.legend()
    fig_s.tight_layout()
    fig_s.savefig(out_dir / "end_of_cycle_soc_trends.png", dpi=150)
    plt.close(fig_s)

    # Export end-of-cycle degradation summary CSV
    deg_df = pd.DataFrame(
        {
            "cycle_index": cycle_x[: len(lli_a)],
            "lli_a_pct": lli_a,
            "lli_b_pct": lli_b,
            "lam_neg_a_pct": lam_neg_a,
            "lam_neg_b_pct": lam_neg_b,
            "lam_pos_a_pct": lam_pos_a,
            "lam_pos_b_pct": lam_pos_b,
            "resistance_a_ohm": res_a,
            "resistance_b_ohm": res_b,
        }
    )
    deg_csv = out_dir / "degradation_by_cycle.csv"
    deg_df.to_csv(deg_csv, index=False)

    report = {
        "experiment": {
            "model": "PyBaMMCellModel",
            "parameter_set": "Chen2020",
            "degradation_options": degradation_options,
            "parameter_overrides": parameter_overrides,
            "cycles_requested": cycles,
            "cycles_completed": int(result.completed_cycles),
            "full_cycle_count_requested": int(getattr(result, "full_cycle_count_requested", cycles)),
            "full_cycles_completed": int(getattr(result, "full_cycles_completed", result.completed_cycles // 2)),
            "event_count_requested": int(getattr(result, "event_count_requested", cycles)),
            "event_count_executed": int(getattr(result, "event_count_executed", result.completed_cycles)),
            "dt_s": dt_s,
            "stop_reason": result.stop_reason,
            "runtime_wall_s": runtime_wall_s,
        },
        "artifacts": {
            "output_dir": str(out_dir),
            "trace_csv": str(trace_csv),
            "cycle_summary_csv": str(cycle_summary_csv),
            "degradation_by_cycle_csv": str(deg_csv),
            "plots": [
                str(out_dir / "voltage_overlay_cycles_1_10_25_50.png"),
                str(out_dir / "resistance_vs_cycle.png"),
                str(out_dir / "lli_vs_cycle.png"),
                str(out_dir / "lam_neg_vs_cycle.png"),
                str(out_dir / "lam_pos_vs_cycle.png"),
                str(out_dir / "throughput_ah_vs_cycle.png"),
                str(out_dir / "end_of_cycle_soc_trends.png"),
            ],
        },
    }

    report_json = out_dir / "report.json"
    report_json.write_text(json.dumps(report, indent=2))

    print(f"OUTPUT_DIR={out_dir}")
    print(f"CYCLES_COMPLETED={result.completed_cycles}")
    print(f"STOP_REASON={result.stop_reason}")
    print(f"RUNTIME_WALL_S={runtime_wall_s:.3f}")
    print(f"REPORT_JSON={report_json}")


if __name__ == "__main__":
    main()
