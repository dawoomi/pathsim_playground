from __future__ import annotations

import json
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
    """PyBaMM cell model variant that records degradation variables each step."""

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
    """Rebuild DFN with degradation options for validation-only experiment."""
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
        last_i = idx[-1]
        if last_i < len(trace):
            out.append(trace[last_i])
        else:
            out.append(float("nan"))
    return out


def main() -> None:
    cycles = 6
    dt_s = 60.0

    degradation_options = {
        "SEI": ("reaction limited", "none"),
        "loss of active material": "reaction-driven",
    }
    # Slightly accelerated parameters for visible short-run trend.
    parameter_overrides = {
        "SEI kinetic rate constant [m.s-1]": 1e-10,
        "Negative electrode reaction-driven LAM factor [m3.mol-1]": 1e-6,
        "Positive electrode reaction-driven LAM factor [m3.mol-1]": 1e-6,
    }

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

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts/output") / f"visible_aging_experiment_{ts}"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Time-series export
    df_trace = pd.DataFrame(
        {
            "time_s": result.time_trace,
            "cycle_index": result.cycle_index_trace,
            "va_v": result.va_trace,
            "vb_v": result.vb_trace,
            "soc_a_pct": result.soc_a_trace,
            "soc_b_pct": result.soc_b_trace,
            "lli_a_pct": cell_a.degradation_trace.lli_pct[: len(result.time_trace)],
            "lli_b_pct": cell_b.degradation_trace.lli_pct[: len(result.time_trace)],
            "lam_neg_a_pct": cell_a.degradation_trace.lam_neg_pct[: len(result.time_trace)],
            "lam_neg_b_pct": cell_b.degradation_trace.lam_neg_pct[: len(result.time_trace)],
            "sei_loss_a_ah": cell_a.degradation_trace.sei_capacity_loss_ah[: len(result.time_trace)],
            "sei_loss_b_ah": cell_b.degradation_trace.sei_capacity_loss_ah[: len(result.time_trace)],
            "resistance_a_ohm": cell_a.degradation_trace.resistance_ohm[: len(result.time_trace)],
            "resistance_b_ohm": cell_b.degradation_trace.resistance_ohm[: len(result.time_trace)],
        }
    )
    trace_csv = out_dir / "trace_with_degradation.csv"
    df_trace.to_csv(trace_csv, index=False)

    # Cycle summary export
    cycle_summary_csv = out_dir / "cycle_summary.csv"
    pd.DataFrame(result.cycle_summaries).to_csv(cycle_summary_csv, index=False)

    cycle_x = list(range(1, max(result.cycle_index_trace) + 1 if result.cycle_index_trace else 1))
    lli_a_by_cycle = _end_of_cycle_values(cell_a.degradation_trace.lli_pct, result.cycle_index_trace)
    lli_b_by_cycle = _end_of_cycle_values(cell_b.degradation_trace.lli_pct, result.cycle_index_trace)
    res_a_by_cycle = _end_of_cycle_values(cell_a.degradation_trace.resistance_ohm, result.cycle_index_trace)
    res_b_by_cycle = _end_of_cycle_values(cell_b.degradation_trace.resistance_ohm, result.cycle_index_trace)
    lam_a_by_cycle = _end_of_cycle_values(cell_a.degradation_trace.lam_neg_pct, result.cycle_index_trace)
    lam_b_by_cycle = _end_of_cycle_values(cell_b.degradation_trace.lam_neg_pct, result.cycle_index_trace)
    sei_a_by_cycle = _end_of_cycle_values(cell_a.degradation_trace.sei_capacity_loss_ah, result.cycle_index_trace)
    sei_b_by_cycle = _end_of_cycle_values(cell_b.degradation_trace.sei_capacity_loss_ah, result.cycle_index_trace)

    # Plot 1: Voltage vs Time
    fig1, ax1 = plt.subplots(figsize=(10, 4))
    ax1.plot(result.time_trace, result.va_trace, label="Cell A")
    ax1.plot(result.time_trace, result.vb_trace, label="Cell B")
    ax1.set_title("Voltage vs Time")
    ax1.set_xlabel("Time [s]")
    ax1.set_ylabel("Voltage [V]")
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    fig1.tight_layout()
    fig1.savefig(out_dir / "voltage_vs_time.png", dpi=150)
    plt.close(fig1)

    # Plot 2: SOC vs Time
    fig2, ax2 = plt.subplots(figsize=(10, 4))
    ax2.plot(result.time_trace, result.soc_a_trace, label="Cell A")
    ax2.plot(result.time_trace, result.soc_b_trace, label="Cell B")
    ax2.set_title("SOC vs Time")
    ax2.set_xlabel("Time [s]")
    ax2.set_ylabel("SOC [%]")
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    fig2.tight_layout()
    fig2.savefig(out_dir / "soc_vs_time.png", dpi=150)
    plt.close(fig2)

    # Plot 3: LLI vs Cycle
    fig3, ax3 = plt.subplots(figsize=(8, 4))
    ax3.plot(cycle_x[: len(lli_a_by_cycle)], lli_a_by_cycle, marker="o", label="Cell A")
    ax3.plot(cycle_x[: len(lli_b_by_cycle)], lli_b_by_cycle, marker="o", label="Cell B")
    ax3.set_title("LLI vs Cycle")
    ax3.set_xlabel("Cycle")
    ax3.set_ylabel("LLI [%]")
    ax3.grid(True, alpha=0.3)
    ax3.legend()
    fig3.tight_layout()
    fig3.savefig(out_dir / "lli_vs_cycle.png", dpi=150)
    plt.close(fig3)

    # Plot 4: Resistance vs Cycle
    fig4, ax4 = plt.subplots(figsize=(8, 4))
    ax4.plot(cycle_x[: len(res_a_by_cycle)], res_a_by_cycle, marker="o", label="Cell A")
    ax4.plot(cycle_x[: len(res_b_by_cycle)], res_b_by_cycle, marker="o", label="Cell B")
    ax4.set_title("Resistance vs Cycle")
    ax4.set_xlabel("Cycle")
    ax4.set_ylabel("Resistance [Ohm]")
    ax4.grid(True, alpha=0.3)
    ax4.legend()
    fig4.tight_layout()
    fig4.savefig(out_dir / "resistance_vs_cycle.png", dpi=150)
    plt.close(fig4)

    # Plot 5: Additional degradation variables
    fig5, axes = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    axes[0].plot(cycle_x[: len(lam_a_by_cycle)], lam_a_by_cycle, marker="o", label="LAM neg A")
    axes[0].plot(cycle_x[: len(lam_b_by_cycle)], lam_b_by_cycle, marker="o", label="LAM neg B")
    axes[0].set_ylabel("LAM neg [%]")
    axes[0].set_title("LAM (Negative Electrode) vs Cycle")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].plot(cycle_x[: len(sei_a_by_cycle)], sei_a_by_cycle, marker="o", label="SEI loss A")
    axes[1].plot(cycle_x[: len(sei_b_by_cycle)], sei_b_by_cycle, marker="o", label="SEI loss B")
    axes[1].set_xlabel("Cycle")
    axes[1].set_ylabel("SEI capacity loss [Ah]")
    axes[1].set_title("SEI Capacity Loss vs Cycle")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()
    fig5.tight_layout()
    fig5.savefig(out_dir / "degradation_variables_vs_cycle.png", dpi=150)
    plt.close(fig5)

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
        },
        "artifacts": {
            "output_dir": str(out_dir),
            "trace_csv": str(trace_csv),
            "cycle_summary_csv": str(cycle_summary_csv),
            "plots": [
                str(out_dir / "voltage_vs_time.png"),
                str(out_dir / "soc_vs_time.png"),
                str(out_dir / "lli_vs_cycle.png"),
                str(out_dir / "resistance_vs_cycle.png"),
                str(out_dir / "degradation_variables_vs_cycle.png"),
            ],
        },
    }

    report_json = out_dir / "report.json"
    report_json.write_text(json.dumps(report, indent=2))

    print(f"OUTPUT_DIR={out_dir}")
    print(f"CYCLES_COMPLETED={result.completed_cycles}")
    print(f"STOP_REASON={result.stop_reason}")
    print(f"REPORT_JSON={report_json}")


if __name__ == "__main__":
    main()
