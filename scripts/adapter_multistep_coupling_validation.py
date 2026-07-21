"""Gate N5: Multi-step adapter coupling validation.

Coupling sequence (Sequence A):
  1. Sample Va_n, Vb_n from cell wrappers at t_n.
  2. Solve Ia_n, Ib_n, Vbus_n via PathSim algebraic constraints.
  3. Apply Ia_n, Ib_n to current-driven cell wrappers.
  4. Advance cell states over dt to t_{n+1}.
  5. Repeat.

Sign convention (positive = discharge from cell into bus):
  - Ia > 0  means cell A is discharging into the bus.
  - Ia < 0  means cell A is being charged from the bus.
  - At Ipack=0, if Va > Vb then Ia > 0 and Ib < 0.

Scope guardrails:
  - No production-pack code changes.
  - No CurrentSplitter modifications.
  - No degradation or aging model changes.
  - No modifications to existing PyBaMMCellModel wrapper contract.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field
from pathlib import Path
import sys
from typing import List

import numpy as np
from pathsim import Connection, Simulation
from pathsim.blocks import AlgebraicConstraint, Constant

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pybamm_cell_model import PyBaMMCellModel

# ─── constants ───────────────────────────────────────────────────────────────
SIGN_ZERO_TOL = 1e-12   # branch currents below this are treated as zero for sign check
KCL_PASS_TOL  = 1e-9   # A
KVL_PASS_TOL  = 1e-9   # V

# ─── data structures ─────────────────────────────────────────────────────────

@dataclass
class TraceRow:
    step_index: int
    time_s: float
    dt_s: float
    soc_a_pct: float
    soc_b_pct: float
    soc_gap_pct: float
    va_v: float
    vb_v: float
    voltage_gap_v: float
    ia_a: float
    ib_a: float
    ipack_a: float
    vbus_v: float
    rc_a_ohm: float
    rc_b_ohm: float
    kcl_residual_a: float
    kvl_residual_a_v: float
    kvl_residual_b_v: float
    equalization_current_abs_a: float
    sign_opposite: bool
    current_direction_interpretation: str


@dataclass
class DtSweepResult:
    dt_s: float
    passed: bool
    failure_reasons: List[str]
    n_steps: int
    initial_voltage_gap_v: float
    final_voltage_gap_v: float
    initial_soc_gap_pct: float
    final_soc_gap_pct: float
    max_abs_kcl_residual_a: float
    max_abs_kvl_residual_a_v: float
    max_abs_kvl_residual_b_v: float
    equalization_observed: bool
    trace: List[TraceRow] = field(default_factory=list)


# ─── network solver ───────────────────────────────────────────────────────────

def _solve_network(
    va_v: float,
    vb_v: float,
    ipack_a: float,
    rc_a_ohm: float,
    rc_b_ohm: float,
    x0: tuple[float, float, float],
) -> tuple[float, float, float]:
    """Solve Ia, Ib, Vbus via PathSim AlgebraicConstraint KCL/KVL residuals."""
    src_va  = Constant(float(va_v))
    src_vb  = Constant(float(vb_v))
    src_ip  = Constant(float(ipack_a))

    def residual(x, u):
        ia, ib, vbus = x
        va, vb, ip   = u
        return np.array([
            va - ia * rc_a_ohm - vbus,
            vb - ib * rc_b_ohm - vbus,
            ia + ib - ip,
        ], dtype=float)

    ac  = AlgebraicConstraint(func=residual, x0=list(x0))
    sim = Simulation(
        blocks=[src_va, src_vb, src_ip, ac],
        connections=[
            Connection(src_va[0], ac[0]),
            Connection(src_vb[0], ac[1]),
            Connection(src_ip[0], ac[2]),
        ],
        dt=0.1, log=False,
    )
    sim.run(duration=0.2, reset=True, adaptive=False)
    return float(ac.outputs[0]), float(ac.outputs[1]), float(ac.outputs[2])


# ─── helpers ─────────────────────────────────────────────────────────────────

def _sign_opposite(ia: float, ib: float) -> bool:
    if abs(ia) <= SIGN_ZERO_TOL or abs(ib) <= SIGN_ZERO_TOL:
        return False
    return (ia > 0) != (ib > 0)


def _direction_label(ia: float, ib: float, va: float, vb: float, ipack: float) -> str:
    if abs(ipack) <= SIGN_ZERO_TOL:
        if abs(ia) <= SIGN_ZERO_TOL and abs(ib) <= SIGN_ZERO_TOL:
            return "rest_no_mismatch"
        if ia > SIGN_ZERO_TOL and ib < -SIGN_ZERO_TOL:
            return "rest_equalization_A_discharges_B_charges"
        if ia < -SIGN_ZERO_TOL and ib > SIGN_ZERO_TOL:
            return "rest_equalization_B_discharges_A_charges"
    elif ipack > 0:
        return "pack_discharge"
    else:
        return "pack_charge"
    return "unknown"


# ─── single dt run ────────────────────────────────────────────────────────────

def _run_one_dt(
    dt_s: float,
    ipack_a: float,
    rc_a_ohm: float,
    rc_b_ohm: float,
    soc_a_init: float,
    soc_b_init: float,
    duration_s: float,
) -> DtSweepResult:
    cell_a = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=soc_a_init, parameter_set="Chen2020")
    cell_b = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=soc_b_init, parameter_set="Chen2020")

    n_steps = max(1, int(round(duration_s / dt_s)))
    x0 = (0.0, 0.0, 0.5 * (cell_a.get_voltage() + cell_b.get_voltage()))
    trace: List[TraceRow] = []

    for step in range(n_steps + 1):
        time_s   = step * dt_s
        va_v     = float(cell_a.get_voltage())
        vb_v     = float(cell_b.get_voltage())
        soc_a    = float(cell_a.get_soc())
        soc_b    = float(cell_b.get_soc())

        ia_a, ib_a, vbus_v = _solve_network(va_v, vb_v, ipack_a, rc_a_ohm, rc_b_ohm, x0)
        x0 = (ia_a, ib_a, vbus_v)

        kcl = (ia_a + ib_a) - ipack_a
        kvl_a = va_v - ia_a * rc_a_ohm - vbus_v
        kvl_b = vb_v - ib_a * rc_b_ohm - vbus_v

        trace.append(TraceRow(
            step_index=step,
            time_s=float(time_s),
            dt_s=float(dt_s),
            soc_a_pct=soc_a,
            soc_b_pct=soc_b,
            soc_gap_pct=soc_a - soc_b,
            va_v=va_v,
            vb_v=vb_v,
            voltage_gap_v=va_v - vb_v,
            ia_a=ia_a,
            ib_a=ib_a,
            ipack_a=float(ipack_a),
            vbus_v=vbus_v,
            rc_a_ohm=float(rc_a_ohm),
            rc_b_ohm=float(rc_b_ohm),
            kcl_residual_a=kcl,
            kvl_residual_a_v=kvl_a,
            kvl_residual_b_v=kvl_b,
            equalization_current_abs_a=max(abs(ia_a), abs(ib_a)),
            sign_opposite=_sign_opposite(ia_a, ib_a),
            current_direction_interpretation=_direction_label(ia_a, ib_a, va_v, vb_v, ipack_a),
        ))

        if step < n_steps:
            cell_a.update(ia_a, dt_s)
            cell_b.update(ib_a, dt_s)

    first, last = trace[0], trace[-1]
    max_kcl  = max(abs(r.kcl_residual_a)   for r in trace)
    max_kvl_a= max(abs(r.kvl_residual_a_v) for r in trace)
    max_kvl_b= max(abs(r.kvl_residual_b_v) for r in trace)

    equalization_observed = any(r.sign_opposite for r in trace)

    failure_reasons: list[str] = []
    if max_kcl > KCL_PASS_TOL:
        failure_reasons.append(f"KCL residual exceeded tolerance: max={max_kcl:.3e}")
    if max_kvl_a > KVL_PASS_TOL:
        failure_reasons.append(f"KVL_A residual exceeded tolerance: max={max_kvl_a:.3e}")
    if max_kvl_b > KVL_PASS_TOL:
        failure_reasons.append(f"KVL_B residual exceeded tolerance: max={max_kvl_b:.3e}")
    if not equalization_observed:
        failure_reasons.append("No opposite-sign equalization current observed despite voltage mismatch")
    if abs(first.voltage_gap_v) > 1e-9:
        vgap_trend_ok = abs(last.voltage_gap_v) < abs(first.voltage_gap_v)
        if not vgap_trend_ok:
            failure_reasons.append(
                f"Voltage gap did not decrease: initial={first.voltage_gap_v:.9e}, "
                f"final={last.voltage_gap_v:.9e}"
            )

    return DtSweepResult(
        dt_s=dt_s,
        passed=len(failure_reasons) == 0,
        failure_reasons=failure_reasons,
        n_steps=n_steps,
        initial_voltage_gap_v=float(first.voltage_gap_v),
        final_voltage_gap_v=float(last.voltage_gap_v),
        initial_soc_gap_pct=float(first.soc_gap_pct),
        final_soc_gap_pct=float(last.soc_gap_pct),
        max_abs_kcl_residual_a=float(max_kcl),
        max_abs_kvl_residual_a_v=float(max_kvl_a),
        max_abs_kvl_residual_b_v=float(max_kvl_b),
        equalization_observed=equalization_observed,
        trace=trace,
    )


# ─── output writers ───────────────────────────────────────────────────────────

_TRACE_FIELDS = [
    "step_index", "time_s", "dt_s",
    "soc_a_pct", "soc_b_pct", "soc_gap_pct",
    "va_v", "vb_v", "voltage_gap_v",
    "ia_a", "ib_a", "ipack_a", "vbus_v",
    "rc_a_ohm", "rc_b_ohm",
    "kcl_residual_a", "kvl_residual_a_v", "kvl_residual_b_v",
    "equalization_current_abs_a", "sign_opposite",
    "current_direction_interpretation",
]


def _write_combined_csv(path: Path, sweep_results: list[DtSweepResult]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=_TRACE_FIELDS)
        writer.writeheader()
        for sr in sweep_results:
            for row in sr.trace:
                writer.writerow(row.__dict__)


def _write_report(path: Path, sweep_results: list[DtSweepResult], overall: str) -> None:
    lines: list[str] = []

    lines += [
        "# Gate N5: Multi-Step Adapter Coupling Validation Report",
        "",
        "## Case",
        "N5-A: Rest equalization",
        "- `Ipack = 0`",
        "- `SOC_A_initial > SOC_B_initial` (100% vs 80%)",
        "- `RcA = RcB = 0.1 ohm`",
        "- Validation window: 600 s per dt",
        "",
        "## Sign Convention",
        "- `Ia > 0`: Cell A discharges into bus.",
        "- `Ia < 0`: Cell A is charged from bus.",
        "- At `Ipack = 0`, if `Va > Vb` then expected `Ia > 0`, `Ib < 0`.",
        "",
        "## Primary Pass Criteria",
        "1. Non-zero opposite-sign branch currents while `Va != Vb`.",
        "2. KCL residual max <= 1e-9 A.",
        "3. KVL residuals max <= 1e-9 V.",
        "4. Voltage gap magnitude decreasing over the run.",
        "",
        "## SOC Gap Note",
        "SOC gap is a secondary indicator only and is not used as a primary pass/fail criterion.",
        "",
        "## Timestep Sweep Results",
        "",
        "| dt_s | n_steps | PASS/FAIL | max KCL residual | max KVL_A residual | max KVL_B residual | initial voltage gap | final voltage gap | equalization observed |",
        "|---|---|---|---|---|---|---|---|---|",
    ]

    for sr in sweep_results:
        verdict = "PASS" if sr.passed else "FAIL"
        lines.append(
            f"| {sr.dt_s} | {sr.n_steps} | {verdict} "
            f"| {sr.max_abs_kcl_residual_a:.3e} "
            f"| {sr.max_abs_kvl_residual_a_v:.3e} "
            f"| {sr.max_abs_kvl_residual_b_v:.3e} "
            f"| {sr.initial_voltage_gap_v:.9f} "
            f"| {sr.final_voltage_gap_v:.9f} "
            f"| {sr.equalization_observed} |"
        )

    lines += ["", "## Per-dt Details"]
    for sr in sweep_results:
        verdict = "PASS" if sr.passed else "FAIL"
        lines += [
            f"### dt = {sr.dt_s} s",
            f"- Result: {verdict}",
            f"- Steps: {sr.n_steps}",
            f"- Initial SOC gap: {sr.initial_soc_gap_pct:.9f} %",
            f"- Final SOC gap: {sr.final_soc_gap_pct:.9f} %",
            f"- Initial voltage gap: {sr.initial_voltage_gap_v:.9f} V",
            f"- Final voltage gap: {sr.final_voltage_gap_v:.9f} V",
            f"- max |KCL residual|: {sr.max_abs_kcl_residual_a:.3e} A",
            f"- max |KVL_A residual|: {sr.max_abs_kvl_residual_a_v:.3e} V",
            f"- max |KVL_B residual|: {sr.max_abs_kvl_residual_b_v:.3e} V",
            f"- Equalization observed: {sr.equalization_observed}",
        ]
        if sr.failure_reasons:
            lines.append("- Failure reasons:")
            for reason in sr.failure_reasons:
                lines.append(f"  - {reason}")
        lines.append("")

    lines += [
        "## Overall Result",
        f"**{overall}**",
        "",
        "## Conclusion",
    ]
    if overall == "PASS":
        lines.append(
            "Sequence A adapter coupling is electrically consistent over multiple steps. "
            "Non-zero opposite-sign equalization currents were produced at Ipack=0 while Va != Vb. "
            "KCL and KVL residuals remained near machine precision. "
            "Voltage gap magnitude decreased as expected."
        )
    else:
        lines.append(
            "One or more dt configurations failed validation criteria. "
            "Review per-dt details above for specific failure reasons."
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ─── main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    root = ROOT
    trace_csv = root / "adapter_multistep_coupling_validation_trace.csv"
    report_md = root / "adapter_multistep_coupling_validation_report.md"

    dt_values = [0.1, 1.0, 10.0, 60.0]
    ipack_a   = 0.0
    rc_a_ohm  = 0.1
    rc_b_ohm  = 0.1
    soc_a_init = 100.0
    soc_b_init = 80.0
    duration_s = 600.0

    sweep_results: list[DtSweepResult] = []
    for dt_s in dt_values:
        print(f"Running dt={dt_s} s ...", flush=True)
        result = _run_one_dt(dt_s, ipack_a, rc_a_ohm, rc_b_ohm, soc_a_init, soc_b_init, duration_s)
        sweep_results.append(result)
        verdict = "PASS" if result.passed else "FAIL"
        print(f"  -> {verdict}  "
              f"max_kcl={result.max_abs_kcl_residual_a:.3e}  "
              f"max_kvl={max(result.max_abs_kvl_residual_a_v, result.max_abs_kvl_residual_b_v):.3e}  "
              f"vgap {result.initial_voltage_gap_v:.6f}->{result.final_voltage_gap_v:.6f}")

    all_passed = all(r.passed for r in sweep_results)
    overall = "PASS" if all_passed else "FAIL"

    _write_combined_csv(trace_csv, sweep_results)
    _write_report(report_md, sweep_results, overall)

    print(f"\noverall={overall}")
    print(f"trace_csv={trace_csv}")
    print(f"report_md={report_md}")


if __name__ == "__main__":
    main()
