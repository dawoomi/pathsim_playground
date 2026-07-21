"""Gate N6: Adapter coupling with actual PyBaMMCellModel wrapper interface.

This script explicitly uses the actual PyBaMMCellModel public contract:
  - constructor: PyBaMMCellModel(capacity_ah, initial_soc_pct, parameter_set)
  - state update: cell.update(current, dt)
  - voltage read:  cell.get_voltage()
  - soc read:      cell.get_soc()

Sequence A adapter timing:
  1. Sample Va, Vb from wrappers at t_n.
  2. Solve Ia, Ib, Vbus via PathSim KCL/KVL algebraic constraints.
  3. Apply Ia to cell_a.update(Ia, dt) and Ib to cell_b.update(Ib, dt).
  4. Advance to t_{n+1}. Repeat.

Sign convention (positive = discharge into bus):
  Ia > 0 -> cell A discharges.  Ia < 0 -> cell A charges.
  At Ipack=0, Va > Vb => Ia > 0, Ib < 0.

Scope guardrails:
  - No production pack code changes.
  - No CurrentSplitter changes.
  - No degradation/aging changes.
  - No PyBaMMCellModel contract changes.
"""

from __future__ import annotations

import csv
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

KCL_PASS_TOL  = 1e-9
KVL_PASS_TOL  = 1e-9
SIGN_ZERO_TOL = 1e-12


# ─── data ────────────────────────────────────────────────────────────────────

@dataclass
class Row:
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
    sign_opposite: bool
    equalization_current_abs_a: float
    current_sign_convention: str


@dataclass
class RunResult:
    dt_s: float
    passed: bool
    failure_reasons: List[str]
    n_steps: int
    initial_voltage_gap_v: float
    final_voltage_gap_v: float
    initial_soc_gap_pct: float
    final_soc_gap_pct: float
    max_abs_kcl_a: float
    max_abs_kvl_a_v: float
    max_abs_kvl_b_v: float
    equalization_observed: bool
    wrapper_interface_error: bool
    trace: List[Row] = field(default_factory=list)


# ─── network solver ───────────────────────────────────────────────────────────

def _solve(va: float, vb: float, ip: float, rca: float, rcb: float,
           x0: tuple[float, float, float]) -> tuple[float, float, float]:
    """Solve [Ia, Ib, Vbus] via PathSim AlgebraicConstraint."""
    src_va = Constant(float(va))
    src_vb = Constant(float(vb))
    src_ip = Constant(float(ip))

    def residual(x, u):
        ia, ib, vbus = x
        va_, vb_, ip_ = u
        return np.array([
            va_ - ia * rca - vbus,
            vb_ - ib * rcb - vbus,
            ia + ib - ip_,
        ], dtype=float)

    ac = AlgebraicConstraint(func=residual, x0=list(x0))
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


# ─── one dt run ───────────────────────────────────────────────────────────────

def _run(dt_s: float, rca: float, rcb: float,
         soc_a_init: float, soc_b_init: float,
         ipack: float, duration_s: float) -> RunResult:

    # Instantiate actual PyBaMMCellModel wrappers using public constructor.
    cell_a = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=soc_a_init, parameter_set="Chen2020")
    cell_b = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=soc_b_init, parameter_set="Chen2020")

    n_steps = max(1, int(round(duration_s / dt_s)))
    x0 = (0.0, 0.0, 0.5 * (cell_a.get_voltage() + cell_b.get_voltage()))
    trace: List[Row] = []
    wrapper_error = False

    for step in range(n_steps + 1):
        time_s = step * dt_s

        # Step 1: Sample Va, Vb from wrappers.
        va = float(cell_a.get_voltage())
        vb = float(cell_b.get_voltage())
        soc_a = float(cell_a.get_soc())
        soc_b = float(cell_b.get_soc())

        # Step 2: Solve network unknowns.
        ia, ib, vbus = _solve(va, vb, ipack, rca, rcb, x0)
        x0 = (ia, ib, vbus)

        kcl = (ia + ib) - ipack
        kvl_a = va - ia * rca - vbus
        kvl_b = vb - ib * rcb - vbus
        sign_opp = (abs(ia) > SIGN_ZERO_TOL and abs(ib) > SIGN_ZERO_TOL
                    and (ia > 0) != (ib > 0))

        trace.append(Row(
            step_index=step,
            time_s=float(time_s),
            dt_s=float(dt_s),
            soc_a_pct=soc_a,
            soc_b_pct=soc_b,
            soc_gap_pct=soc_a - soc_b,
            va_v=va,
            vb_v=vb,
            voltage_gap_v=va - vb,
            ia_a=ia,
            ib_a=ib,
            ipack_a=float(ipack),
            vbus_v=vbus,
            rc_a_ohm=float(rca),
            rc_b_ohm=float(rcb),
            kcl_residual_a=kcl,
            kvl_residual_a_v=kvl_a,
            kvl_residual_b_v=kvl_b,
            sign_opposite=sign_opp,
            equalization_current_abs_a=max(abs(ia), abs(ib)),
            current_sign_convention="positive=discharge",
        ))

        # Step 3: Apply solved currents to actual wrappers via update(current, dt).
        if step < n_steps:
            try:
                cell_a.update(ia, dt_s)
                cell_b.update(ib, dt_s)
            except Exception as exc:
                wrapper_error = True
                print(f"[N6] wrapper update error at step {step}, dt={dt_s}: {exc}")
                break

    first, last = trace[0], trace[-1]
    max_kcl   = max(abs(r.kcl_residual_a)   for r in trace)
    max_kvl_a = max(abs(r.kvl_residual_a_v) for r in trace)
    max_kvl_b = max(abs(r.kvl_residual_b_v) for r in trace)
    eq_obs    = any(r.sign_opposite for r in trace)

    failures: list[str] = []
    if wrapper_error:
        failures.append("wrapper update() raised an exception")
    if max_kcl > KCL_PASS_TOL:
        failures.append(f"KCL residual exceeded tolerance: max={max_kcl:.3e}")
    if max_kvl_a > KVL_PASS_TOL:
        failures.append(f"KVL_A residual exceeded tolerance: max={max_kvl_a:.3e}")
    if max_kvl_b > KVL_PASS_TOL:
        failures.append(f"KVL_B residual exceeded tolerance: max={max_kvl_b:.3e}")
    if not eq_obs:
        failures.append("no opposite-sign equalization current observed despite voltage mismatch")
    if abs(first.voltage_gap_v) > 1e-9:
        if not (abs(last.voltage_gap_v) < abs(first.voltage_gap_v)):
            failures.append(
                f"voltage gap did not decrease: initial={first.voltage_gap_v:.9e}, "
                f"final={last.voltage_gap_v:.9e}"
            )

    return RunResult(
        dt_s=dt_s, passed=len(failures) == 0,
        failure_reasons=failures, n_steps=n_steps,
        initial_voltage_gap_v=float(first.voltage_gap_v),
        final_voltage_gap_v=float(last.voltage_gap_v),
        initial_soc_gap_pct=float(first.soc_gap_pct),
        final_soc_gap_pct=float(last.soc_gap_pct),
        max_abs_kcl_a=float(max_kcl),
        max_abs_kvl_a_v=float(max_kvl_a),
        max_abs_kvl_b_v=float(max_kvl_b),
        equalization_observed=eq_obs,
        wrapper_interface_error=wrapper_error,
        trace=trace,
    )


# ─── output writers ───────────────────────────────────────────────────────────

_FIELDS = [
    "step_index", "time_s", "dt_s",
    "soc_a_pct", "soc_b_pct", "soc_gap_pct",
    "va_v", "vb_v", "voltage_gap_v",
    "ia_a", "ib_a", "ipack_a", "vbus_v",
    "rc_a_ohm", "rc_b_ohm",
    "kcl_residual_a", "kvl_residual_a_v", "kvl_residual_b_v",
    "sign_opposite", "equalization_current_abs_a", "current_sign_convention",
]


def _write_csv(path: Path, runs: list[RunResult]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=_FIELDS)
        w.writeheader()
        for run in runs:
            for row in run.trace:
                w.writerow(row.__dict__)


def _write_report(path: Path, runs: list[RunResult], overall: str,
                  design_md: Path) -> None:
    first_run = runs[0]
    lines: list[str] = [
        "# Gate N6: Adapter + PyBaMMCellModel Wrapper Coupling Report",
        "",
        "## Purpose",
        "Validate whether Sequence A adapter coupling can be connected to the actual",
        "current-driven PyBaMMCellModel wrapper without changing its public contract.",
        "",
        "## Prior Gate N5 Summary",
        "- Gate N5 multi-step adapter validation: PASS (all dt).",
        "- Used same PyBaMMCellModel wrappers; Gate N6 makes this interface use explicit.",
        "- N5 confirmed: KCL=0, KVL near machine precision, voltage gap decreased.",
        "",
        "## Wrapper Interface Used",
        "```",
        "PyBaMMCellModel(capacity_ah, initial_soc_pct, parameter_set)",
        "cell.update(current, dt)    # Sequence A step 3",
        "cell.get_voltage()          # Sequence A step 1",
        "cell.get_soc()              # diagnostic only",
        "```",
        "No wrapper contract changes were made.",
        "",
        "## Current Sign Convention",
        "- Positive: discharge (current flows from cell into bus).",
        "- Negative: charge (current flows from bus into cell).",
        "- At `Ipack=0`, `Va > Vb` => `Ia > 0`, `Ib < 0`.",
        "",
        "## Sequence A Timing Implementation",
        "```",
        "for each step:",
        "  Va = cell_a.get_voltage()     # sample",
        "  Vb = cell_b.get_voltage()     # sample",
        "  Ia, Ib, Vbus = solve(...)     # PathSim algebraic",
        "  cell_a.update(Ia, dt)         # apply",
        "  cell_b.update(Ib, dt)         # apply",
        "```",
        "",
        "## Test Setup",
        f"- Cell A: capacity=5.0 Ah, initial_soc={first_run.initial_soc_gap_pct + 80.0:.1f}% (approx)",
        "- Cell B: capacity=5.0 Ah, initial_soc=80%",
        "- Ipack = 0 A",
        "- RcA = 0.1 ohm, RcB = 0.1 ohm",
        "- Duration: 600 s per dt",
        "",
        "## Result Summary",
        "",
        "| dt_s | n_steps | PASS/FAIL | wrapper_error | max KCL | max KVL_A | max KVL_B | initial vgap | final vgap | eq observed |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]

    for r in runs:
        verdict = "PASS" if r.passed else "FAIL"
        lines.append(
            f"| {r.dt_s} | {r.n_steps} | {verdict} | {r.wrapper_interface_error}"
            f" | {r.max_abs_kcl_a:.3e} | {r.max_abs_kvl_a_v:.3e} | {r.max_abs_kvl_b_v:.3e}"
            f" | {r.initial_voltage_gap_v:.9f} | {r.final_voltage_gap_v:.9f} | {r.equalization_observed} |"
        )

    lines += ["", "## Per-dt Details"]
    for r in runs:
        verdict = "PASS" if r.passed else "FAIL"
        lines += [
            f"### dt = {r.dt_s} s",
            f"- Result: **{verdict}**",
            f"- Steps: {r.n_steps}",
            f"- Wrapper interface error: {r.wrapper_interface_error}",
            f"- Initial voltage gap: {r.initial_voltage_gap_v:.9f} V",
            f"- Final voltage gap: {r.final_voltage_gap_v:.9f} V",
            f"- Initial SOC gap: {r.initial_soc_gap_pct:.9f} % (secondary)",
            f"- Final SOC gap: {r.final_soc_gap_pct:.9f} % (secondary)",
            f"- max |KCL residual|: {r.max_abs_kcl_a:.3e} A",
            f"- max |KVL_A residual|: {r.max_abs_kvl_a_v:.3e} V",
            f"- max |KVL_B residual|: {r.max_abs_kvl_b_v:.3e} V",
            f"- Equalization observed: {r.equalization_observed}",
        ]
        if r.failure_reasons:
            lines.append("- Failure reasons:")
            for fr in r.failure_reasons:
                lines.append(f"  - {fr}")
        lines.append("")

    lines += [
        "## Overall Verdict",
        f"**{overall}**",
        "",
        "## Interpretation",
    ]
    if overall == "PASS":
        lines += [
            "Actual current-driven PyBaMMCellModel wrappers can be coupled to an external algebraic "
            "KCL/KVL network through a Sequence A adapter loop in an isolated minimal PoC.",
            "",
            "- The public wrapper contract (`update(current, dt)` / `get_voltage()`) was used without modification.",
            "- Branch currents solved by PathSim algebraic constraints were accepted by the wrapper without errors.",
            "- Non-zero opposite-sign Ia/Ib appeared at Ipack=0 when Va != Vb.",
            "- KCL and KVL residuals remained near machine precision throughout.",
            "- Voltage gap decreased consistently across all tested dt values.",
        ]
    else:
        lines += [
            "One or more dt configurations failed. See per-dt details and failure reasons above.",
        ]

    lines += [
        "",
        "## Limitations",
        "- This is an isolated minimal PoC. Not a production pack architecture.",
        "- Does not validate degradation, aging, capacity mismatch, or multi-cycle behavior.",
        "- Does not replace or modify the CurrentSplitter architecture.",
        "- SOC gap movement was logged as a secondary diagnostic only.",
        "",
        "## Next Recommended Gate",
        "- Gate N7: short-duration charge/discharge cycle through the same Sequence A adapter loop.",
        "- Validate that Ipack != 0 cases maintain KCL/KVL consistency and that current sharing is physically plausible.",
        "",
        "## Design Document Reference",
        f"- {design_md.name}",
    ]

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ─── main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    root = ROOT
    design_md = root / "adapter_pybamm_wrapper_coupling_design.md"
    trace_csv = root / "adapter_pybamm_wrapper_coupling_trace.csv"
    report_md = root / "adapter_pybamm_wrapper_coupling_report.md"

    dt_values  = [0.1, 1.0, 10.0, 60.0]
    ipack      = 0.0
    rca = rcb  = 0.1
    soc_a_init = 100.0
    soc_b_init = 80.0
    duration_s = 600.0

    runs: list[RunResult] = []
    for dt_s in dt_values:
        print(f"Running dt={dt_s} s ...", flush=True)
        r = _run(dt_s, rca, rcb, soc_a_init, soc_b_init, ipack, duration_s)
        runs.append(r)
        verdict = "PASS" if r.passed else "FAIL"
        print(
            f"  -> {verdict}  wrapper_err={r.wrapper_interface_error}  "
            f"max_kcl={r.max_abs_kcl_a:.3e}  "
            f"max_kvl={max(r.max_abs_kvl_a_v, r.max_abs_kvl_b_v):.3e}  "
            f"vgap {r.initial_voltage_gap_v:.6f}->{r.final_voltage_gap_v:.6f}"
        )

    overall = "PASS" if all(r.passed for r in runs) else "FAIL"
    _write_csv(trace_csv, runs)
    _write_report(report_md, runs, overall, design_md)

    print(f"\noverall={overall}")
    print(f"trace_csv={trace_csv}")
    print(f"report_md={report_md}")


if __name__ == "__main__":
    main()
