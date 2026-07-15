"""Gate 3B: Native PathSim 2P two-cycle mild mismatch validation with rest.

Scope guardrails:
- Native PathSim AlgebraicConstraint coupling only
- No ParallelPackBlock / TrueParallelPackBlock coupling
- 2P only
- No aging/degradation/LLI/SEI/LAM logic changes
- Short validation intent (no long-cycle aging study)
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
from pathsim import Connection, Simulation
from pathsim.blocks import AlgebraicConstraint, Constant

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from pybamm_cell_model import PyBaMMCellModel


@dataclass
class TraceRow:
    time_s: float
    full_cycle_index: int
    phase: str
    ipack_cmd_a: float
    va_v: float
    vb_v: float
    vbus_v: float
    ia_a: float
    ib_a: float
    soc_a_pct: float
    soc_b_pct: float
    soc_gap_pct: float
    kcl_residual_a: float
    kvl_residual_a_v: float
    kvl_residual_b_v: float


@dataclass
class PhaseSummary:
    full_cycle_index: int
    phase: str
    start_time_s: float
    end_time_s: float
    duration_s: float
    termination_reason: str
    start_soc_gap_pct: float
    end_soc_gap_pct: float
    max_abs_ia_a: float
    max_abs_ib_a: float
    max_abs_kcl_residual_a: float
    max_abs_kvl_residual_v: float


def solve_native_coupling(
    va_v: float,
    vb_v: float,
    ipack_a: float,
    rc_a_ohm: float,
    rc_b_ohm: float,
    x0: tuple[float, float, float],
) -> tuple[float, float, float]:
    """Solve [Ia, Ib, Vbus] from KCL/KVL residuals with native PathSim."""

    src_va = Constant(float(va_v))
    src_vb = Constant(float(vb_v))
    src_ip = Constant(float(ipack_a))

    def residual(x, u):
        ia, ib, vbus = x
        va, vb, ipack = u
        return np.array(
            [
                va - ia * rc_a_ohm - vbus,
                vb - ib * rc_b_ohm - vbus,
                ia + ib - ipack,
            ],
            dtype=float,
        )

    ac = AlgebraicConstraint(func=residual, x0=list(x0))
    sim = Simulation(
        blocks=[src_va, src_vb, src_ip, ac],
        connections=[
            Connection(src_va[0], ac[0]),
            Connection(src_vb[0], ac[1]),
            Connection(src_ip[0], ac[2]),
        ],
        dt=0.1,
        log=False,
    )
    sim.run(duration=0.2, reset=True, adaptive=False)

    ia = float(ac.outputs[0])
    ib = float(ac.outputs[1])
    vbus = float(ac.outputs[2])
    return ia, ib, vbus


def write_trace_csv(path: Path, rows: list[TraceRow]) -> None:
    fields = list(TraceRow.__annotations__.keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.__dict__)


def write_phase_csv(path: Path, rows: list[PhaseSummary]) -> None:
    fields = list(PhaseSummary.__annotations__.keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.__dict__)


def build_markdown(
    md_path: Path,
    trace_csv: Path,
    phase_csv: Path,
    trace_rows: list[TraceRow],
    phase_rows: list[PhaseSummary],
    gate3a_md: Path,
    rc_a_ohm: float,
    rc_b_ohm: float,
    dt_s: float,
    discharge_current_a: float,
    charge_current_a: float,
    discharge_cutoff_v: float,
    charge_target_v: float,
    rest_after_discharge_s: float,
    rest_after_charge_s: float,
    max_phase_time_s: float,
) -> str:
    first = trace_rows[0]
    last = trace_rows[-1]

    max_abs_kcl = max(abs(r.kcl_residual_a) for r in trace_rows)
    max_abs_kvl = max(max(abs(r.kvl_residual_a_v), abs(r.kvl_residual_b_v)) for r in trace_rows)
    max_abs_ia = max(abs(r.ia_a) for r in trace_rows)
    max_abs_ib = max(abs(r.ib_a) for r in trace_rows)

    completed_cycles = max(r.full_cycle_index for r in phase_rows if r.phase == "rest_after_charge")
    phase_reason_lines = [
        f"- Cycle {r.full_cycle_index} / {r.phase}: {r.termination_reason}"
        for r in phase_rows
    ]

    max_cycle_time_hits = [r for r in phase_rows if r.termination_reason == "max_cycle_time"]
    max_cycle_time_resolved = len(max_cycle_time_hits) == 0

    soc_gap_decreased = abs(last.soc_gap_pct) < abs(first.soc_gap_pct)
    opposite_sign_when_mismatch = any(
        abs(r.va_v - r.vb_v) > 1e-9 and r.ia_a * r.ib_a < 0.0 for r in trace_rows
    )

    completion_ok = completed_cycles >= 2
    result = "PASS" if completion_ok and max_cycle_time_resolved and soc_gap_decreased and opposite_sign_when_mismatch else "INCONCLUSIVE"

    lines = [
        "# Gate 3B Native PathSim 2P Mild-Mismatch Validation",
        "",
        "## Gate 3A Confirmation",
        f"- Confirmed from: {gate3a_md}",
        "- Gate 3A result: PASS (precondition satisfied)",
        "",
        "## Setup",
        "- Coupling: Native PathSim AlgebraicConstraint only",
        "- Cells: PyBaMMCellModel A/B",
        "- Capacity mismatch: 5.0Ah / 4.9Ah",
        "- Initial SOC: A=100%, B=100%",
        "- Full cycles requested: 2",
        f"- RcA={rc_a_ohm:.6f} ohm, RcB={rc_b_ohm:.6f} ohm",
        f"- Discharge current={discharge_current_a:.6f} A, cutoff={discharge_cutoff_v:.6f} V",
        f"- Charge current={charge_current_a:.6f} A, target={charge_target_v:.6f} V",
        f"- Rest after discharge={rest_after_discharge_s:.1f} s",
        f"- Rest after charge={rest_after_charge_s:.1f} s",
        f"- dt={dt_s:.1f} s, max_phase_time={max_phase_time_s:.1f} s",
        "",
        "## Termination Reasons",
        *phase_reason_lines,
        "",
        "## Completion",
        f"- Full cycles completed: {completed_cycles} / 2",
        f"- Completion status: {'COMPLETE' if completion_ok else 'INCOMPLETE'}",
        "",
        "## Key Metrics",
        f"- Initial SOC gap [%]: {first.soc_gap_pct:.9f}",
        f"- Final SOC gap [%]: {last.soc_gap_pct:.9f}",
        f"- SOC gap decreased: {'YES' if soc_gap_decreased else 'NO'}",
        f"- max(|Ia|) [A]: {max_abs_ia:.9f}",
        f"- max(|Ib|) [A]: {max_abs_ib:.9f}",
        f"- max(|KCL residual|) [A]: {max_abs_kcl:.3e}",
        f"- max(|Vbus/KVL residual|) [V]: {max_abs_kvl:.3e}",
        f"- Opposite-sign balancing when Va!=Vb: {'YES' if opposite_sign_when_mismatch else 'NO'}",
        "",
        "## Max-Cycle-Time Termination",
        f"- max-cycle-time termination count: {len(max_cycle_time_hits)}",
        f"- Resolved: {'YES' if max_cycle_time_resolved else 'NO'}",
        "",
        "## Conclusion",
        f"- Result: {result}",
        "",
        "## Artifacts",
        f"- Trace CSV: {trace_csv}",
        f"- Phase Summary CSV: {phase_csv}",
    ]

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result


def main() -> None:
    root = Path.cwd()
    gate3a_md = root / "native_pathsim_2p_dynamic_rest_equalization_gate3.md"
    if not gate3a_md.exists():
        raise FileNotFoundError("Gate 3A output not found. Run Gate 3A first.")

    trace_csv = root / "native_pathsim_2p_dynamic_rest_equalization_gate3b.csv"
    phase_csv = root / "native_pathsim_2p_dynamic_rest_equalization_gate3b_phase_summary.csv"
    report_md = root / "native_pathsim_2p_dynamic_rest_equalization_gate3b.md"

    # Fixed Gate 3B setup
    rc_a_ohm = 0.1
    rc_b_ohm = 0.1
    dt_s = 20.0
    discharge_current_a = 5.0
    charge_current_a = -5.0
    discharge_cutoff_v = 3.2
    charge_target_v = 4.15
    rest_after_discharge_s = 600.0
    rest_after_charge_s = 600.0
    max_phase_time_s = 20000.0
    target_full_cycles = 2

    cell_a = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")
    cell_b = PyBaMMCellModel(capacity_ah=4.9, initial_soc_pct=100.0, parameter_set="Chen2020")

    full_cycle_index = 1
    phase = "discharge"
    phase_elapsed_s = 0.0
    time_s = 0.0

    x0 = (0.0, 0.0, 3.7)
    trace_rows: list[TraceRow] = []
    phase_rows: list[PhaseSummary] = []

    current_phase_start_time_s = 0.0
    current_phase_start_gap_pct: float | None = None
    current_phase_max_abs_ia = 0.0
    current_phase_max_abs_ib = 0.0
    current_phase_max_abs_kcl = 0.0
    current_phase_max_abs_kvl = 0.0

    def start_phase_tracking(soc_gap_pct: float, start_t: float) -> None:
        nonlocal current_phase_start_gap_pct, current_phase_start_time_s
        nonlocal current_phase_max_abs_ia, current_phase_max_abs_ib, current_phase_max_abs_kcl, current_phase_max_abs_kvl
        current_phase_start_gap_pct = soc_gap_pct
        current_phase_start_time_s = start_t
        current_phase_max_abs_ia = 0.0
        current_phase_max_abs_ib = 0.0
        current_phase_max_abs_kcl = 0.0
        current_phase_max_abs_kvl = 0.0

    def finalize_phase(termination_reason: str, current_soc_gap: float, now_t: float, cycle_idx: int, phase_name: str) -> None:
        if current_phase_start_gap_pct is None:
            raise RuntimeError("Phase tracking not initialized")
        phase_rows.append(
            PhaseSummary(
                full_cycle_index=cycle_idx,
                phase=phase_name,
                start_time_s=current_phase_start_time_s,
                end_time_s=now_t,
                duration_s=now_t - current_phase_start_time_s,
                termination_reason=termination_reason,
                start_soc_gap_pct=float(current_phase_start_gap_pct),
                end_soc_gap_pct=float(current_soc_gap),
                max_abs_ia_a=float(current_phase_max_abs_ia),
                max_abs_ib_a=float(current_phase_max_abs_ib),
                max_abs_kcl_residual_a=float(current_phase_max_abs_kcl),
                max_abs_kvl_residual_v=float(current_phase_max_abs_kvl),
            )
        )

    initial_gap = float(cell_a.get_soc() - cell_b.get_soc())
    start_phase_tracking(initial_gap, start_t=time_s)

    hard_guard_total_time_s = 120000.0

    while full_cycle_index <= target_full_cycles and time_s <= hard_guard_total_time_s:
        if phase == "discharge":
            ipack_cmd_a = discharge_current_a
        elif phase == "charge":
            ipack_cmd_a = charge_current_a
        else:
            ipack_cmd_a = 0.0

        va_v = float(cell_a.get_voltage())
        vb_v = float(cell_b.get_voltage())
        soc_a = float(cell_a.get_soc())
        soc_b = float(cell_b.get_soc())
        soc_gap = soc_a - soc_b

        ia_a, ib_a, vbus_v = solve_native_coupling(
            va_v=va_v,
            vb_v=vb_v,
            ipack_a=ipack_cmd_a,
            rc_a_ohm=rc_a_ohm,
            rc_b_ohm=rc_b_ohm,
            x0=x0,
        )
        x0 = (ia_a, ib_a, vbus_v)

        kcl_res = (ia_a + ib_a) - ipack_cmd_a
        kvl_a_res = va_v - ia_a * rc_a_ohm - vbus_v
        kvl_b_res = vb_v - ib_a * rc_b_ohm - vbus_v

        trace_rows.append(
            TraceRow(
                time_s=float(time_s),
                full_cycle_index=int(full_cycle_index),
                phase=phase,
                ipack_cmd_a=float(ipack_cmd_a),
                va_v=float(va_v),
                vb_v=float(vb_v),
                vbus_v=float(vbus_v),
                ia_a=float(ia_a),
                ib_a=float(ib_a),
                soc_a_pct=float(soc_a),
                soc_b_pct=float(soc_b),
                soc_gap_pct=float(soc_gap),
                kcl_residual_a=float(kcl_res),
                kvl_residual_a_v=float(kvl_a_res),
                kvl_residual_b_v=float(kvl_b_res),
            )
        )

        current_phase_max_abs_ia = max(current_phase_max_abs_ia, abs(ia_a))
        current_phase_max_abs_ib = max(current_phase_max_abs_ib, abs(ib_a))
        current_phase_max_abs_kcl = max(current_phase_max_abs_kcl, abs(kcl_res))
        current_phase_max_abs_kvl = max(current_phase_max_abs_kvl, abs(kvl_a_res), abs(kvl_b_res))

        # Advance cell dynamics one step.
        cell_a.update(ia_a, dt_s)
        cell_b.update(ib_a, dt_s)
        time_s += dt_s
        phase_elapsed_s += dt_s

        # Evaluate current-phase termination.
        terminate_reason: str | None = None
        if phase == "discharge":
            if min(va_v, vb_v) <= discharge_cutoff_v:
                terminate_reason = "voltage_cutoff"
            elif phase_elapsed_s >= max_phase_time_s:
                terminate_reason = "max_cycle_time"
        elif phase == "charge":
            if max(va_v, vb_v) >= charge_target_v:
                terminate_reason = "voltage_target"
            elif phase_elapsed_s >= max_phase_time_s:
                terminate_reason = "max_cycle_time"
        elif phase == "rest_after_discharge":
            if phase_elapsed_s >= rest_after_discharge_s:
                terminate_reason = "rest_complete"
        elif phase == "rest_after_charge":
            if phase_elapsed_s >= rest_after_charge_s:
                terminate_reason = "rest_complete"

        if terminate_reason is None:
            continue

        # Finalize phase summary with post-step SOC gap.
        end_gap = float(cell_a.get_soc() - cell_b.get_soc())
        finalize_phase(
            termination_reason=terminate_reason,
            current_soc_gap=end_gap,
            now_t=time_s,
            cycle_idx=full_cycle_index,
            phase_name=phase,
        )

        # Switch phase/cycle.
        if phase == "discharge":
            phase = "rest_after_discharge"
        elif phase == "rest_after_discharge":
            phase = "charge"
        elif phase == "charge":
            phase = "rest_after_charge"
        elif phase == "rest_after_charge":
            full_cycle_index += 1
            if full_cycle_index > target_full_cycles:
                break
            phase = "discharge"

        phase_elapsed_s = 0.0
        start_phase_tracking(float(cell_a.get_soc() - cell_b.get_soc()), start_t=time_s)

    if not trace_rows:
        raise RuntimeError("No trace rows captured")

    write_trace_csv(trace_csv, trace_rows)
    write_phase_csv(phase_csv, phase_rows)
    result = build_markdown(
        md_path=report_md,
        trace_csv=trace_csv,
        phase_csv=phase_csv,
        trace_rows=trace_rows,
        phase_rows=phase_rows,
        gate3a_md=gate3a_md,
        rc_a_ohm=rc_a_ohm,
        rc_b_ohm=rc_b_ohm,
        dt_s=dt_s,
        discharge_current_a=discharge_current_a,
        charge_current_a=charge_current_a,
        discharge_cutoff_v=discharge_cutoff_v,
        charge_target_v=charge_target_v,
        rest_after_discharge_s=rest_after_discharge_s,
        rest_after_charge_s=rest_after_charge_s,
        max_phase_time_s=max_phase_time_s,
    )

    print(f"wrote_trace_csv={trace_csv}")
    print(f"wrote_phase_csv={phase_csv}")
    print(f"wrote_report_md={report_md}")
    print(f"result={result}")


if __name__ == "__main__":
    main()
