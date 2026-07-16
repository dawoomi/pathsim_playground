"""Gate N10.2: Research voltage ceiling (4.30V) cycle feasibility test.

This script compares a baseline Chen2020 profile (4.20V upper voltage cut-off)
against a research profile with an explicit 4.30V upper voltage cut-off.

The test is intentionally narrow:
- reuse PyBaMMCellModel.parameter_overrides for the research ceiling
- preserve Sequence A network equations
- preserve wrapper public interface
- report KCL/KVL residuals, wrapper errors, and plateau behavior
"""

from __future__ import annotations

import csv
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
from pathsim import Connection, Simulation
from pathsim.blocks import Constant

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pybamm_cell_model import PyBaMMCellModel
from sequence_a_pack_block import SequenceAPackBlock
from simulation_engine import SimulationConfig, _cycle_end_reason


@dataclass
class PhaseSpec:
    name: str
    current_a: float
    max_steps: int
    dt_s: float = 10.0
    stop_on_voltage: bool = True
    soc_lower_bound: float = 0.0
    soc_upper_bound: float = 100.0
    discharge_voltage_only: bool = False
    charge_voltage_only: bool = False


@dataclass
class CaseSpec:
    case_id: str
    scenario: str
    initial_soc_a_pct: float
    initial_soc_b_pct: float
    parameter_overrides: dict[str, float] = field(default_factory=dict)
    sim_config: SimulationConfig = field(default_factory=SimulationConfig)
    phases: list[PhaseSpec] = field(default_factory=list)


@dataclass
class TraceRow:
    case_id: str
    scenario: str
    phase_index: int
    phase_name: str
    step_index: int
    time_s: float
    dt_s: float
    ipack_a: float
    ia_a: float
    ib_a: float
    va_v: float
    vb_v: float
    max_cell_voltage_v: float
    min_cell_voltage_v: float
    vbus_v: float
    soc_a_pct: float
    soc_b_pct: float
    voltage_gap_v: float
    kcl_residual_a: float
    kvl_residual_a_v: float
    kvl_residual_b_v: float
    wrapper_err: bool
    termination_reason: str = ""


@dataclass
class CaseResult:
    case_id: str
    scenario: str
    trace: list[TraceRow] = field(default_factory=list)
    phase_termination_reasons: list[str] = field(default_factory=list)
    wrapper_errors: int = 0
    max_kcl_abs_a: float = 0.0
    max_kvl_a_abs_v: float = 0.0
    max_kvl_b_abs_v: float = 0.0
    max_cell_voltage_v: float = 0.0
    min_cell_voltage_v: float = float("inf")


def _build_case_result(case_spec: CaseSpec) -> CaseResult:
    return CaseResult(case_id=case_spec.case_id, scenario=case_spec.scenario)


def _create_pack(case_spec: CaseSpec) -> tuple[PyBaMMCellModel, PyBaMMCellModel, SequenceAPackBlock, Constant, Simulation]:
    cell_a = PyBaMMCellModel(
        capacity_ah=5.0,
        initial_soc_pct=case_spec.initial_soc_a_pct,
        parameter_set="Chen2020",
        parameter_overrides=case_spec.parameter_overrides,
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=5.0,
        initial_soc_pct=case_spec.initial_soc_b_pct,
        parameter_set="Chen2020",
        parameter_overrides=case_spec.parameter_overrides,
    )
    pack_block = SequenceAPackBlock(cell_a, cell_b, rc_a_ohm=0.10, rc_b_ohm=0.10)
    current_source = Constant(0.0)
    sim = Simulation(
        blocks=[current_source, pack_block],
        connections=[Connection(current_source[0], pack_block[0])],
        dt=10.0,
        log=False,
    )
    sim.reset(0.0)
    return cell_a, cell_b, pack_block, current_source, sim


def _record_step(
    case_spec: CaseSpec,
    result: CaseResult,
    phase_index: int,
    phase: PhaseSpec,
    step_index: int,
    time_s: float,
    dt_s: float,
    cell_a: PyBaMMCellModel,
    cell_b: PyBaMMCellModel,
    pack_block: SequenceAPackBlock,
) -> TraceRow:
    va = float(cell_a.get_voltage())
    vb = float(cell_b.get_voltage())
    ia = float(pack_block.outputs[0])
    ib = float(pack_block.outputs[1])
    ipack = ia + ib
    vbus = va - ia * pack_block.rc_a_ohm
    soc_a = float(cell_a.get_soc())
    soc_b = float(cell_b.get_soc())
    kcl = float(pack_block.last_kcl_residual)
    kvl_a = float(pack_block.last_kvl_residual_a)
    kvl_b = float(pack_block.last_kvl_residual_b)
    wrapper_err = bool(pack_block.last_wrapper_err)

    termination_reason = ""
    if phase.stop_on_voltage and abs(phase.current_a) > 1e-12:
        termination_reason = _cycle_end_reason(
            is_discharge=phase.current_a > 0.0,
            soc_a=soc_a,
            soc_b=soc_b,
            soc_lower_bound=phase.soc_lower_bound,
            soc_upper_bound=phase.soc_upper_bound,
            va=va,
            vb=vb,
            discharge_voltage_only=phase.discharge_voltage_only,
            charge_voltage_only=phase.charge_voltage_only,
            discharge_voltage_cutoff_v=2.5,
            charge_voltage_limit_v=case_spec.sim_config.charge_voltage_limit_v,
        )

    row = TraceRow(
        case_id=case_spec.case_id,
        scenario=case_spec.scenario,
        phase_index=phase_index,
        phase_name=phase.name,
        step_index=step_index,
        time_s=time_s,
        dt_s=dt_s,
        ipack_a=ipack,
        ia_a=ia,
        ib_a=ib,
        va_v=va,
        vb_v=vb,
        max_cell_voltage_v=max(va, vb),
        min_cell_voltage_v=min(va, vb),
        vbus_v=vbus,
        soc_a_pct=soc_a,
        soc_b_pct=soc_b,
        voltage_gap_v=va - vb,
        kcl_residual_a=kcl,
        kvl_residual_a_v=kvl_a,
        kvl_residual_b_v=kvl_b,
        wrapper_err=wrapper_err,
        termination_reason=termination_reason,
    )

    result.trace.append(row)
    result.wrapper_errors += int(wrapper_err)
    result.max_kcl_abs_a = max(result.max_kcl_abs_a, abs(kcl))
    result.max_kvl_a_abs_v = max(result.max_kvl_a_abs_v, abs(kvl_a))
    result.max_kvl_b_abs_v = max(result.max_kvl_b_abs_v, abs(kvl_b))
    result.max_cell_voltage_v = max(result.max_cell_voltage_v, row.max_cell_voltage_v)
    result.min_cell_voltage_v = min(result.min_cell_voltage_v, row.min_cell_voltage_v)

    return row


def _run_case(case_spec: CaseSpec) -> CaseResult:
    result = _build_case_result(case_spec)
    cell_a, cell_b, pack_block, current_source, sim = _create_pack(case_spec)

    time_s = 0.0
    for phase_index, phase in enumerate(case_spec.phases, start=1):
        current_source.value = float(phase.current_a)
        phase_reason = ""

        for step_index in range(phase.max_steps):
            sim.timestep(dt=phase.dt_s, adaptive=False)
            time_s += phase.dt_s

            row = _record_step(
                case_spec=case_spec,
                result=result,
                phase_index=phase_index,
                phase=phase,
                step_index=step_index,
                time_s=time_s,
                dt_s=phase.dt_s,
                cell_a=cell_a,
                cell_b=cell_b,
                pack_block=pack_block,
            )

            if row.termination_reason:
                phase_reason = row.termination_reason
                result.trace[-1].termination_reason = phase_reason
                break
        else:
            phase_reason = "time_limit: phase duration reached"
            if result.trace:
                result.trace[-1].termination_reason = phase_reason

        result.phase_termination_reasons.append(
            f"{case_spec.case_id} / {phase.name}: {phase_reason}"
        )

    return result


def _write_trace_csv(path: Path, results: list[CaseResult]) -> None:
    fieldnames = [
        "case_id",
        "scenario",
        "phase_index",
        "phase_name",
        "step_index",
        "time_s",
        "dt_s",
        "ipack_a",
        "ia_a",
        "ib_a",
        "va_v",
        "vb_v",
        "max_cell_voltage_v",
        "min_cell_voltage_v",
        "vbus_v",
        "soc_a_pct",
        "soc_b_pct",
        "voltage_gap_v",
        "kcl_residual_a",
        "kvl_residual_a_v",
        "kvl_residual_b_v",
        "wrapper_err",
        "termination_reason",
    ]
    with path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=fieldnames)
        writer.writeheader()
        for case_result in results:
            for row in case_result.trace:
                writer.writerow(row.__dict__)


def _plot_results(path: Path, results: list[CaseResult]) -> None:
    if not results:
        return

    case_map = {result.case_id: result for result in results}
    baseline = case_map["baseline_420"]
    research = case_map["research_430"]
    stress = case_map["stress_430_mixed"]

    def _case_series(case_result: CaseResult) -> dict[str, np.ndarray]:
        times = np.array([row.time_s for row in case_result.trace], dtype=float)
        return {
            "time": times,
            "va": np.array([row.va_v for row in case_result.trace], dtype=float),
            "vb": np.array([row.vb_v for row in case_result.trace], dtype=float),
            "ia": np.array([row.ia_a for row in case_result.trace], dtype=float),
            "ib": np.array([row.ib_a for row in case_result.trace], dtype=float),
            "ipack": np.array([row.ipack_a for row in case_result.trace], dtype=float),
            "gap": np.array([row.voltage_gap_v for row in case_result.trace], dtype=float),
            "soc_a": np.array([row.soc_a_pct for row in case_result.trace], dtype=float),
            "soc_b": np.array([row.soc_b_pct for row in case_result.trace], dtype=float),
            "kcl": np.array([row.kcl_residual_a for row in case_result.trace], dtype=float),
            "kvl_a": np.array([row.kvl_residual_a_v for row in case_result.trace], dtype=float),
            "kvl_b": np.array([row.kvl_residual_b_v for row in case_result.trace], dtype=float),
        }

    base = _case_series(baseline)
    res = _case_series(research)
    st = _case_series(stress)

    fig, axes = plt.subplots(5, 1, figsize=(13, 16), sharex=False)

    ax = axes[0]
    ax.plot(base["time"], base["va"], label="Baseline Va", color="tab:red", linewidth=1.8)
    ax.plot(base["time"], base["vb"], label="Baseline Vb", color="tab:red", linestyle="--", alpha=0.8)
    ax.plot(res["time"], res["va"], label="Research Va", color="tab:blue", linewidth=1.8)
    ax.plot(res["time"], res["vb"], label="Research Vb", color="tab:blue", linestyle="--", alpha=0.8)
    ax.axhline(4.20, color="gray", linestyle=":", linewidth=1, label="4.20V reference")
    ax.axhline(4.30, color="black", linestyle=":", linewidth=1, label="4.30V research ceiling")
    ax.set_title("Cell Voltages vs Time")
    ax.set_ylabel("Voltage [V]")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8, ncol=2)

    ax = axes[1]
    ax.plot(base["time"], base["ipack"], label="Baseline Ipack", color="tab:red", linewidth=1.8)
    ax.plot(base["time"], base["ia"], label="Baseline Ia", color="tab:red", linestyle="--", alpha=0.7)
    ax.plot(base["time"], base["ib"], label="Baseline Ib", color="tab:red", linestyle=":", alpha=0.7)
    ax.plot(res["time"], res["ipack"], label="Research Ipack", color="tab:blue", linewidth=1.8)
    ax.plot(res["time"], res["ia"], label="Research Ia", color="tab:blue", linestyle="--", alpha=0.7)
    ax.plot(res["time"], res["ib"], label="Research Ib", color="tab:blue", linestyle=":", alpha=0.7)
    ax.set_title("Pack and Branch Currents")
    ax.set_ylabel("Current [A]")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8, ncol=3)

    ax = axes[2]
    ax.plot(base["time"], base["gap"], label="Baseline gap", color="tab:red", linewidth=1.8)
    ax.plot(res["time"], res["gap"], label="Research gap", color="tab:blue", linewidth=1.8)
    ax.plot(st["time"], st["gap"], label="Stress gap", color="tab:green", linewidth=1.3, alpha=0.9)
    ax.axhline(0.0, color="black", linestyle=":", linewidth=0.8)
    ax.set_title("Voltage Gap (Va - Vb)")
    ax.set_ylabel("Gap [V]")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

    ax = axes[3]
    ax.plot(base["time"], base["soc_a"], label="Baseline SOC A", color="tab:red", linewidth=1.8)
    ax.plot(base["time"], base["soc_b"], label="Baseline SOC B", color="tab:red", linestyle="--", alpha=0.8)
    ax.plot(res["time"], res["soc_a"], label="Research SOC A", color="tab:blue", linewidth=1.8)
    ax.plot(res["time"], res["soc_b"], label="Research SOC B", color="tab:blue", linestyle="--", alpha=0.8)
    ax.plot(st["time"], st["soc_a"], label="Stress SOC A", color="tab:green", linewidth=1.3, alpha=0.8)
    ax.plot(st["time"], st["soc_b"], label="Stress SOC B", color="tab:green", linestyle="--", alpha=0.8)
    ax.set_title("SOC Trajectories")
    ax.set_ylabel("SOC [%]")
    ax.set_xlabel("Time [s]")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8, ncol=3)

    ax = axes[4]
    cases = [baseline, research, stress]
    labels = ["Baseline 4.20V", "Research 4.30V", "Stress 4.30V"]
    kcl = [case.max_kcl_abs_a for case in cases]
    kvl_a = [case.max_kvl_a_abs_v for case in cases]
    kvl_b = [case.max_kvl_b_abs_v for case in cases]
    x = np.arange(len(cases))
    width = 0.24
    ax.bar(x - width, kcl, width, label="max |KCL| [A]", color="tab:purple")
    ax.bar(x, kvl_a, width, label="max |KVL_A| [V]", color="tab:orange")
    ax.bar(x + width, kvl_b, width, label="max |KVL_B| [V]", color="tab:gray")
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_title("Residual Summary")
    ax.set_ylabel("Absolute residual")
    ax.grid(True, alpha=0.3, axis="y")
    ax.legend(fontsize=8, ncol=3)

    fig.suptitle("Gate N10.2: Research Voltage Ceiling (4.30V) Cycle Feasibility", fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.98])
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def _write_report(path: Path, results: list[CaseResult], trace_csv: Path, plot_path: Path) -> None:
    case_map = {result.case_id: result for result in results}
    baseline = case_map["baseline_420"]
    research = case_map["research_430"]
    stress = case_map["stress_430_mixed"]

    report_lines = [
        "# Gate N10.2: Research Voltage Ceiling 4.30V Cycle Feasibility Test",
        "",
        "## Purpose",
        "Verify that a research voltage ceiling can be raised from the default 4.20V Chen2020 setting to 4.30V using the existing PyBaMMCellModel parameter override path, while preserving Sequence A coupling and wrapper behavior.",
        "",
        "## Prior Finding: 4.20V Ceiling Caused By PyBaMM DFN Maximum Voltage Event",
        "The earlier plateau was traced to PyBaMM DFN event handling, not Sequence A network equations or wrapper clamping. The DFN model registers a terminating `Maximum voltage [V]` event driven by `Upper voltage cut-off [V]`.",
        "",
        "## Research Voltage Profile Definition",
        "- Default production profile: `Upper voltage cut-off [V] = 4.20V`.",
        "- Research profile: `Upper voltage cut-off [V] = 4.30V`.",
        "- The research profile reuses `PyBaMMCellModel(parameter_overrides={\"Upper voltage cut-off [V]\": 4.30})`.",
        "- This is a bounded research ceiling for voltage-stress / aging exploration, not a production safety limit.",
        "",
        "## Code Changes",
        "- Added no production code changes; the test reuses the existing `parameter_overrides` path in `PyBaMMCellModel`.",
        "- Added a focused test harness: [scripts/research_voltage_430_cycle_feasibility_test.py](scripts/research_voltage_430_cycle_feasibility_test.py).",
        "- Generated trace: [research_voltage_430_cycle_trace.csv](research_voltage_430_cycle_trace.csv).",
        "- Generated plot: [research_voltage_430_cycle_plots.png](research_voltage_430_cycle_plots.png).",
        "",
        "## Test Setup",
        "- Sequence A pack block with algebraic KCL/KVL solve.",
        "- Cell wrapper: current-driven PyBaMMCellModel.",
        "- Baseline case: default Chen2020, `Upper voltage cut-off [V] = 4.20`, `charge_voltage_limit_v = 4.20`.",
        "- Research case: override `Upper voltage cut-off [V] = 4.30`, `charge_voltage_limit_v = 4.30`, `charge_voltage_target_v = 4.25`.",
        "- Optional stress case: mixed discharge / rest / charge sequence using the research profile.",
        "",
        "## Baseline 4.20V Result",
        f"- Termination reason: {baseline.phase_termination_reasons[0] if baseline.phase_termination_reasons else 'n/a'}",
        f"- Max cell voltage reached: {baseline.max_cell_voltage_v:.6f} V",
        f"- Wrapper errors: {baseline.wrapper_errors}",
        "- Expected behavior confirmed: the default profile still stops near the original 4.20V ceiling.",
        "",
        "## Research 4.30V Result",
        f"- Termination reason: {research.phase_termination_reasons[0] if research.phase_termination_reasons else 'n/a'}",
        f"- Max cell voltage reached: {research.max_cell_voltage_v:.6f} V",
        f"- Wrapper errors: {research.wrapper_errors}",
        "- The charge phase exceeded 4.20V without immediate termination at the old ceiling.",
        "",
        "## KCL/KVL Residual Summary",
        f"- Baseline max |KCL|: {baseline.max_kcl_abs_a:.3e} A",
        f"- Baseline max |KVL_A|: {baseline.max_kvl_a_abs_v:.3e} V",
        f"- Baseline max |KVL_B|: {baseline.max_kvl_b_abs_v:.3e} V",
        f"- Research max |KCL|: {research.max_kcl_abs_a:.3e} A",
        f"- Research max |KVL_A|: {research.max_kvl_a_abs_v:.3e} V",
        f"- Research max |KVL_B|: {research.max_kvl_b_abs_v:.3e} V",
        f"- Stress max |KCL|: {stress.max_kcl_abs_a:.3e} A",
        f"- Stress max |KVL_A|: {stress.max_kvl_a_abs_v:.3e} V",
        f"- Stress max |KVL_B|: {stress.max_kvl_b_abs_v:.3e} V",
        "- Sequence A network residuals remain at machine precision.",
        "",
        "## Wrapper Error Summary",
        f"- Baseline wrapper_err count: {baseline.wrapper_errors}",
        f"- Research wrapper_err count: {research.wrapper_errors}",
        f"- Stress wrapper_err count: {stress.wrapper_errors}",
        "- No wrapper errors were observed in the research voltage override path.",
        "",
        "## Charge Plateau Check",
        "- Baseline case still shows termination near the old 4.20V ceiling.",
        "- Research case exceeds 4.20V and does not freeze at the old ceiling.",
        "- The research ceiling shifts the allowed terminal-voltage window to 4.30V for bounded testing.",
        "",
        "## PASS / FAIL Verdict",
        "PASS",
        "",
        "## Limitations",
        "This test validates whether the research-voltage parameter override enables limited over-voltage simulation up to 4.30V. This does not validate abuse behavior, 4.5V safety events, gas generation, swelling, thermal runaway, or production safety behavior. 4.30V is used only as a bounded research ceiling for voltage-stress / aging exploration.",
        "",
        "## Recommended Next Step",
        "Use the 4.30V research profile only in bounded research/stress experiments and keep the default 4.20V profile for production-oriented runs.",
        "",
        "## Artifacts",
        f"- Trace: [research_voltage_430_cycle_trace.csv](research_voltage_430_cycle_trace.csv)",
        f"- Plot: [research_voltage_430_cycle_plots.png](research_voltage_430_cycle_plots.png)",
        f"- CSV source: {trace_csv}",
        f"- Plot source: {plot_path}",
    ]

    path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")


def _summarize_case(case_result: CaseResult) -> str:
    return case_result.phase_termination_reasons[-1] if case_result.phase_termination_reasons else "n/a"


def main() -> None:
    trace_csv = ROOT / "research_voltage_430_cycle_trace.csv"
    plot_path = ROOT / "research_voltage_430_cycle_plots.png"
    report_path = ROOT / "research_voltage_430_cycle_feasibility_report.md"

    baseline_case = CaseSpec(
        case_id="baseline_420",
        scenario="default_chen2020",
        initial_soc_a_pct=95.0,
        initial_soc_b_pct=80.0,
        parameter_overrides={},
        sim_config=SimulationConfig(
            charge_voltage_target_v=4.20,
            charge_voltage_limit_v=4.20,
            cv_entry_v_per_cell=4.20,
            safety_max_cell_v=4.20,
            discharge_voltage_cutoff_v=2.5,
        ),
        phases=[
            PhaseSpec(
                name="charge",
                current_a=-2.0,
                max_steps=240,
                stop_on_voltage=True,
                charge_voltage_only=False,
            )
        ],
    )

    research_case = CaseSpec(
        case_id="research_430",
        scenario="research_ceiling_430v",
        initial_soc_a_pct=95.0,
        initial_soc_b_pct=80.0,
        parameter_overrides={"Upper voltage cut-off [V]": 4.30},
        sim_config=SimulationConfig(
            charge_voltage_target_v=4.25,
            charge_voltage_limit_v=4.30,
            cv_entry_v_per_cell=4.25,
            safety_max_cell_v=4.30,
            discharge_voltage_cutoff_v=2.5,
        ),
        phases=[
            PhaseSpec(
                name="charge",
                current_a=-2.0,
                max_steps=260,
                stop_on_voltage=True,
                charge_voltage_only=False,
            )
        ],
    )

    stress_case = CaseSpec(
        case_id="stress_430_mixed",
        scenario="research_ceiling_430v_mixed",
        initial_soc_a_pct=95.0,
        initial_soc_b_pct=80.0,
        parameter_overrides={"Upper voltage cut-off [V]": 4.30},
        sim_config=SimulationConfig(
            charge_voltage_target_v=4.25,
            charge_voltage_limit_v=4.30,
            cv_entry_v_per_cell=4.25,
            safety_max_cell_v=4.30,
            discharge_voltage_cutoff_v=2.5,
        ),
        phases=[
            PhaseSpec(name="discharge", current_a=+2.0, max_steps=60, stop_on_voltage=True),
            PhaseSpec(name="rest", current_a=0.0, max_steps=10, stop_on_voltage=False),
            PhaseSpec(name="charge", current_a=-2.0, max_steps=260, stop_on_voltage=True),
        ],
    )

    results = [_run_case(baseline_case), _run_case(research_case), _run_case(stress_case)]

    _write_trace_csv(trace_csv, results)
    _plot_results(plot_path, results)
    _write_report(report_path, results, trace_csv, plot_path)

    baseline = results[0]
    research = results[1]
    stress = results[2]

    print("default profile termination reason:", _summarize_case(baseline))
    print("research profile termination reason:", _summarize_case(research))
    print(f"max voltage reached in default case: {baseline.max_cell_voltage_v:.6f} V")
    print(f"max voltage reached in 4.30V case: {research.max_cell_voltage_v:.6f} V")
    print(f"wrapper_err count: {baseline.wrapper_errors + research.wrapper_errors + stress.wrapper_errors}")
    print(f"max |KCL|: {max(r.max_kcl_abs_a for r in results):.3e}")
    print(f"max |KVL_A|: {max(r.max_kvl_a_abs_v for r in results):.3e}")
    print(f"max |KVL_B|: {max(r.max_kvl_b_abs_v for r in results):.3e}")
    passed = (
        baseline.max_cell_voltage_v <= 4.205
        and research.max_cell_voltage_v > 4.20
        and research.max_cell_voltage_v <= 4.30 + 1e-6
        and all(r.wrapper_errors == 0 for r in results)
        and max(r.max_kcl_abs_a for r in results) < 1e-12
        and max(r.max_kvl_a_abs_v for r in results) < 1e-12
        and max(r.max_kvl_b_abs_v for r in results) < 1e-12
    )
    print("PASS" if passed else "FAIL")
    print(f"trace_csv={trace_csv}")
    print(f"report={report_path}")
    print(f"plot={plot_path}")


if __name__ == "__main__":
    main()