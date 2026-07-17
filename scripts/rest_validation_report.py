"""Rest periods validation report - 2-cycle test with detailed analysis and plots."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pathsim import Connection, Simulation
from pybamm_cell_model import PyBaMMCellModel
from parallel_pack_block import ParallelPackBlock
from current_block import CurrentSource
from simulation_engine import (
    SimulationConfig,
    UPPER_VOLTAGE_CUTOFF_KEY,
    apply_derived_upper_voltage_cutoff,
    derive_charge_voltage_limit,
    run_simulation,
)


def _run_validation_test() -> tuple[Any, dict[str, Any]]:
    """Run 2-cycle validation with rest periods."""
    charge_target_v = 4.20
    charge_limit_v = derive_charge_voltage_limit(charge_target_v)
    upper_cutoff_v = charge_target_v + 0.10

    overrides = apply_derived_upper_voltage_cutoff({}, charge_target_v)

    cell_a = PyBaMMCellModel(
        capacity_ah=3.0,
        initial_soc_pct=99.9,
        parameter_set="Chen2020",
        parameter_overrides=overrides,
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=2.7,
        initial_soc_pct=99.9,
        parameter_set="Chen2020",
        parameter_overrides=overrides,
    )

    pack = ParallelPackBlock(cell_a, cell_b, current_sharing_source="Placeholder Resistance")
    current_source = CurrentSource(0.0)
    connections = [Connection(current_source[0], pack[0])]
    blocks = [current_source, pack]

    sim_config = SimulationConfig(
        charge_voltage_target_v=charge_target_v,
        charge_voltage_limit_v=charge_limit_v,
        cv_entry_v_per_cell=charge_target_v,
        safety_max_cell_v=charge_limit_v,
        discharge_voltage_cutoff_v=3.0,
        discharge_voltage_limit_v=3.0,
        cv_safety_timeout_s=43200.0,
    )

    result = run_simulation(
        blocks=blocks,
        connections=connections,
        current_source=current_source,
        parallel_pack=pack,
        dt=1.0,
        simulation_mode="Full Cycle Mode",
        sim_duration=None,
        max_cycle_time=20000.0,
        pack_current=5.7,
        cycle_count=1,
        alternate_charge_discharge=True,
        soc_lower_bound=0.0,
        soc_upper_bound=100.0,
        rest_duration_s=1800.0,
        sim_config=sim_config,
    )

    stats = {
        "charge_target_v": charge_target_v,
        "charge_limit_v": charge_limit_v,
        "upper_cutoff_v": upper_cutoff_v,
        "cycles_completed": result.completed_cycles,
        "full_cycles_completed": result.full_cycles_completed,
        "charge_taper_count": sum(1 for r in result.cycle_reasons if "cv_taper_current" in r),
        "max_voltage_count": sum(1 for r in result.cycle_reasons if "max_voltage_reached" in r),
        "wrapper_err_count": sum(1 for r in result.cycle_reasons if "wrapper_error" in r),
        "total_steps": len(result.time_trace),
        "rest_candidate_steps": sum(1 for ia, ib in zip(result.ia_trace, result.ib_trace) if abs(ia) < 0.1 and abs(ib) < 0.1),
    }

    return result, stats


def _classify_phase(time_s: float, ia: float, ib: float) -> str:
    """Classify phase based on time and current."""
    i_mag = abs(ia) + abs(ib)
    if i_mag < 0.2:
        return "REST"
    elif ia + ib < -1.0:  # Charging (negative current)
        return "CHARGE"
    elif ia + ib > 1.0:  # Discharging (positive current)
        return "DISCHARGE"
    else:
        return "TRANSITION"


def _write_report(path: Path, result: Any, stats: dict[str, Any]) -> None:
    """Write validation report."""
    lines = [
        "# Streamlit Runtime - Rest Periods Validation Report",
        "",
        "## Objective",
        "Verify that 1800-second rest periods are correctly integrated into the Streamlit runtime simulation path.",
        "",
        "## Configuration",
        f"- charge_voltage_target_v: {stats['charge_target_v']:.2f} V",
        f"- charge_voltage_limit_v: {stats['charge_limit_v']:.2f} V (derived: target × 1.01)",
        f"- Upper voltage cut-off [V]: {stats['upper_cutoff_v']:.2f} V (derived: target + 0.10)",
        f"- Rest after discharge: 1800 s",
        f"- Rest after charge: 1800 s (except final cycle)",
        "",
        "## Test Results",
        f"- Cycles completed: {stats['cycles_completed']}/2 (discharge, charge)",
        f"- Full cycles completed: {stats['full_cycles_completed']}/1",
        f"- Total simulation time: {result.time_trace[-1]:.0f} s",
        f"- Total steps recorded: {stats['total_steps']}",
        "",
        "## Termination Analysis",
        f"- cv_taper_current terminations: {stats['charge_taper_count']}",
        f"- max_voltage_reached terminations: {stats['max_voltage_count']}",
        f"- wrapper_error count: {stats['wrapper_err_count']}",
        "",
        "## Rest Phase Analysis",
        f"- Steps identified as rest (|Ia|<0.1A AND |Ib|<0.1A): {stats['rest_candidate_steps']}",
        f"- Expected rest steps (2 × 1800s @ dt=1s): 3600",
        f"- Rest phase coverage: {100.0 * stats['rest_candidate_steps'] / max(1, stats['total_steps']):.1f}%",
        "",
        "## Final State",
    ]

    if len(result.soc_a_trace) > 0:
        lines.extend([
            f"- Final SOC_A: {result.soc_a_trace[-1]:.2f}%",
            f"- Final SOC_B: {result.soc_b_trace[-1]:.2f}%",
            f"- Final Va: {result.va_trace[-1]:.4f} V",
            f"- Final Vb: {result.vb_trace[-1]:.4f} V",
        ])

    lines.extend([
        "",
        "## Cycle Reasons",
    ])
    for reason in result.cycle_reasons:
        lines.append(f"- {reason}")

    lines.extend([
        "",
        "## PASS Criteria",
        f"✓ All cycles complete: {stats['cycles_completed'] == 2}",
        f"✓ Full cycle completed: {stats['full_cycles_completed'] == 1}",
        f"✓ Charge termination by cv_taper_current: {stats['charge_taper_count'] >= 1}",
        f"✓ No max_voltage_reached: {stats['max_voltage_count'] == 0}",
        f"✓ No wrapper errors: {stats['wrapper_err_count'] == 0}",
        f"✓ Rest phases present: {stats['rest_candidate_steps'] > 1000}",
        "",
        "## Verdict",
    ])

    all_pass = all([
        stats['cycles_completed'] == 2,
        stats['full_cycles_completed'] == 1,
        stats['charge_taper_count'] >= 1,
        stats['max_voltage_count'] == 0,
        stats['wrapper_err_count'] == 0,
        stats['rest_candidate_steps'] > 1000,
    ])

    lines.append("PASS" if all_pass else "FAIL")
    lines.extend([
        "",
        "## Recommendation",
        "Ready for Streamlit live validation" if all_pass else "Fix identified issues before Streamlit testing",
    ])

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _plot_results(path: Path, result: Any) -> None:
    """Generate validation plots."""
    fig, axes = plt.subplots(5, 1, figsize=(14, 16), sharex=True)

    times = np.array(result.time_trace, dtype=float)
    ia = np.array(result.ia_trace, dtype=float)
    ib = np.array(result.ib_trace, dtype=float)
    ipack = ia + ib
    va = np.array(result.va_trace, dtype=float)
    vb = np.array(result.vb_trace, dtype=float)
    soc_a = np.array(result.soc_a_trace, dtype=float)
    soc_b = np.array(result.soc_b_trace, dtype=float)

    # Plot 1: SOC trajectories
    ax = axes[0]
    ax.plot(times, soc_a, label="SOC_A", color="tab:red", linewidth=1.5, alpha=0.8)
    ax.plot(times, soc_b, label="SOC_B", color="tab:blue", linewidth=1.5, alpha=0.8)
    ax.set_ylabel("SOC [%]", fontsize=10)
    ax.set_title("SOC Trajectories during 2-Cycle Test", fontsize=11, fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=9)

    # Plot 2: Pack current with rest phases highlighted
    ax = axes[1]
    ax.plot(times, ipack, label="I_pack", color="tab:orange", linewidth=1)
    # Highlight rest phases (|Ia|<0.1 and |Ib|<0.1)
    rest_mask = np.logical_and(np.abs(ia) < 0.1, np.abs(ib) < 0.1)
    ax.scatter(times[rest_mask], ipack[rest_mask], s=1, color="green", alpha=0.3, label="Rest phase")
    ax.axhline(0, color="black", linestyle=":", linewidth=0.8, alpha=0.5)
    ax.set_ylabel("I_pack [A]", fontsize=10)
    ax.set_title("Pack Current (with rest phases highlighted)", fontsize=11, fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=9)

    # Plot 3: Cell currents
    ax = axes[2]
    ax.plot(times, ia, label="Ia", color="tab:red", linewidth=0.5, alpha=0.7)
    ax.plot(times, ib, label="Ib", color="tab:blue", linewidth=0.5, alpha=0.7)
    ax.axhline(0, color="black", linestyle=":", linewidth=0.8, alpha=0.5)
    ax.set_ylabel("Cell Current [A]", fontsize=10)
    ax.set_title("Individual Cell Currents", fontsize=11, fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=9)

    # Plot 4: Cell voltages
    ax = axes[3]
    ax.plot(times, va, label="Va", color="tab:red", linewidth=0.8, alpha=0.8)
    ax.plot(times, vb, label="Vb", color="tab:blue", linewidth=0.8, alpha=0.8)
    ax.axhline(4.20, color="green", linestyle="--", linewidth=1, label="Target 4.20V", alpha=0.7)
    ax.axhline(4.25, color="orange", linestyle="--", linewidth=1, label="Limit 4.25V", alpha=0.7)
    ax.axhline(4.30, color="red", linestyle="--", linewidth=1, label="Cutoff 4.30V", alpha=0.7)
    ax.set_ylabel("Voltage [V]", fontsize=10)
    ax.set_title("Cell Voltages (with hierarchy markers)", fontsize=11, fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=8, ncol=2)

    # Plot 5: Voltage gap and relaxation during rest
    ax = axes[4]
    v_gap = va - vb
    ax.plot(times, v_gap, color="tab:purple", linewidth=1, label="Va - Vb")
    # Highlight rest phases
    ax.scatter(times[rest_mask], v_gap[rest_mask], s=1, color="green", alpha=0.3, label="Rest phase")
    ax.axhline(0, color="black", linestyle=":", linewidth=0.8, alpha=0.5)
    ax.set_ylabel("Voltage Gap [V]", fontsize=10)
    ax.set_xlabel("Time [s]", fontsize=10)
    ax.set_title("Voltage Gap (showing relaxation during rest phases)", fontsize=11, fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=9)

    fig.suptitle("Streamlit Runtime - Rest Periods Validation (2-Cycle Test)", fontsize=13, fontweight="bold", y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.992])
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    print(f"[REPORT] Plots saved to {path}")


def main():
    print("[REPORT] Starting rest periods validation with report generation...")

    result, stats = _run_validation_test()

    report_path = ROOT / "rest_validation_report.md"
    plot_path = ROOT / "rest_validation_plots.png"

    _write_report(report_path, result, stats)
    _plot_results(plot_path, result)

    print(f"\n[REPORT] Summary:")
    print(f"  Cycles completed: {stats['cycles_completed']}")
    print(f"  Full cycles: {stats['full_cycles_completed']}")
    print(f"  cv_taper_current: {stats['charge_taper_count']}")
    print(f"  max_voltage_reached: {stats['max_voltage_count']}")
    print(f"  wrapper_errors: {stats['wrapper_err_count']}")
    print(f"  Rest steps: {stats['rest_candidate_steps']}")

    verdict = all([
        stats['cycles_completed'] == 2,
        stats['charge_taper_count'] >= 1,
        stats['max_voltage_count'] == 0,
        stats['wrapper_err_count'] == 0,
        stats['rest_candidate_steps'] > 1000,
    ])

    print(f"\n[REPORT] Verdict: {'PASS' if verdict else 'FAIL'}")
    print(f"[REPORT] Report: {report_path}")
    print(f"[REPORT] Plots: {plot_path}")

    return 0 if verdict else 1


if __name__ == "__main__":
    sys.exit(main())
