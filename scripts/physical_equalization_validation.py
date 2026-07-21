"""Gate N7: Physical equalization behavior validation.

Validates whether equalization behavior is physically plausible across
four mismatch scenarios using Sequence A adapter coupling.

Cases:
  A: SOC_A = SOC_B   -> no equalization expected
  B: SOC_A = 100%, SOC_B = 80%  -> standard mismatch
  C: SOC_A = 55%,  SOC_B = 50%  -> small mismatch
  D: SOC_A = 100%, SOC_B = 20%  -> large mismatch

Primary validation is voltage-domain only.
SOC-based conclusions are explicitly prohibited.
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

KCL_TOL = 1e-9
KVL_TOL = 1e-9
SIGN_TOL = 1e-12


# ─── data ─────────────────────────────────────────────────────────────────────

@dataclass
class CaseConfig:
    case_id: str
    soc_a_pct: float
    soc_b_pct: float
    ipack_a: float = 0.0
    rc_a_ohm: float = 0.1
    rc_b_ohm: float = 0.1
    dt_s: float = 10.0
    duration_s: float = 600.0


@dataclass
class Row:
    case_id: str
    step_index: int
    time_s: float
    va_v: float
    vb_v: float
    voltage_gap_v: float
    ia_a: float
    ib_a: float
    current_magnitude_a: float
    ipack_a: float
    vbus_v: float
    kcl_residual_a: float
    kvl_residual_a_v: float
    kvl_residual_b_v: float
    soc_a_pct: float
    soc_b_pct: float
    soc_gap_pct: float
    sign_opposite: bool


@dataclass
class CaseResult:
    cfg: CaseConfig
    trace: List[Row] = field(default_factory=list)
    passed: bool = False
    failure_reasons: List[str] = field(default_factory=list)

    # summary metrics (filled after run)
    initial_vgap_v: float = 0.0
    final_vgap_v: float = 0.0
    initial_current_mag_a: float = 0.0
    final_current_mag_a: float = 0.0
    max_kcl: float = 0.0
    max_kvl_a: float = 0.0
    max_kvl_b: float = 0.0
    vgap_decreased: bool = False
    current_decreased: bool = False
    equalization_observed: bool = False
    oscillation_detected: bool = False
    wrapper_error: bool = False


# ─── network solver ───────────────────────────────────────────────────────────

def _solve(va: float, vb: float, ip: float,
           rca: float, rcb: float,
           x0: tuple[float, float, float]) -> tuple[float, float, float]:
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


# ─── run one case ─────────────────────────────────────────────────────────────

def _run_case(cfg: CaseConfig) -> CaseResult:
    result = CaseResult(cfg=cfg)

    cell_a = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=cfg.soc_a_pct, parameter_set="Chen2020")
    cell_b = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=cfg.soc_b_pct, parameter_set="Chen2020")

    n_steps = max(1, int(round(cfg.duration_s / cfg.dt_s)))
    x0 = (0.0, 0.0, 0.5 * (cell_a.get_voltage() + cell_b.get_voltage()))

    for step in range(n_steps + 1):
        va = float(cell_a.get_voltage())
        vb = float(cell_b.get_voltage())
        soc_a = float(cell_a.get_soc())
        soc_b = float(cell_b.get_soc())

        ia, ib, vbus = _solve(va, vb, cfg.ipack_a, cfg.rc_a_ohm, cfg.rc_b_ohm, x0)
        x0 = (ia, ib, vbus)

        kcl = (ia + ib) - cfg.ipack_a
        kvl_a = va - ia * cfg.rc_a_ohm - vbus
        kvl_b = vb - ib * cfg.rc_b_ohm - vbus
        sign_opp = (abs(ia) > SIGN_TOL and abs(ib) > SIGN_TOL
                    and (ia > 0) != (ib > 0))

        result.trace.append(Row(
            case_id=cfg.case_id,
            step_index=step,
            time_s=float(step * cfg.dt_s),
            va_v=va, vb_v=vb,
            voltage_gap_v=va - vb,
            ia_a=ia, ib_a=ib,
            current_magnitude_a=max(abs(ia), abs(ib)),
            ipack_a=cfg.ipack_a,
            vbus_v=vbus,
            kcl_residual_a=kcl,
            kvl_residual_a_v=kvl_a,
            kvl_residual_b_v=kvl_b,
            soc_a_pct=soc_a, soc_b_pct=soc_b,
            soc_gap_pct=soc_a - soc_b,
            sign_opposite=sign_opp,
        ))

        if step < n_steps:
            try:
                cell_a.update(ia, cfg.dt_s)
                cell_b.update(ib, cfg.dt_s)
            except Exception as exc:
                result.wrapper_error = True
                print(f"  [N7] {cfg.case_id} wrapper error at step {step}: {exc}")
                break

    _evaluate(result)
    return result


def _evaluate(r: CaseResult) -> None:
    trace = r.trace
    if not trace:
        r.failure_reasons.append("no trace captured")
        return

    first, last = trace[0], trace[-1]
    vgaps = [row.voltage_gap_v for row in trace]
    mags  = [row.current_magnitude_a for row in trace]

    r.initial_vgap_v       = float(first.voltage_gap_v)
    r.final_vgap_v         = float(last.voltage_gap_v)
    r.initial_current_mag_a = float(first.current_magnitude_a)
    r.final_current_mag_a  = float(last.current_magnitude_a)
    r.max_kcl  = max(abs(row.kcl_residual_a)   for row in trace)
    r.max_kvl_a= max(abs(row.kvl_residual_a_v) for row in trace)
    r.max_kvl_b= max(abs(row.kvl_residual_b_v) for row in trace)
    r.equalization_observed = any(row.sign_opposite for row in trace)

    # oscillation: count sign changes in vgap trend (excluding near-zero region)
    sign_changes = 0
    prev_sign = None
    for vg in vgaps:
        if abs(vg) < 1e-6:
            continue
        s = 1 if vg > 0 else -1
        if prev_sign is not None and s != prev_sign:
            sign_changes += 1
        prev_sign = s
    r.oscillation_detected = sign_changes > 2

    # vgap and current trend
    r.vgap_decreased    = abs(r.final_vgap_v) < abs(r.initial_vgap_v)
    r.current_decreased = r.final_current_mag_a < r.initial_current_mag_a

    cfg = r.cfg
    failures: list[str] = []

    if r.wrapper_error:
        failures.append("wrapper update() raised exception")

    if r.max_kcl > KCL_TOL:
        failures.append(f"KCL residual exceeded tolerance: {r.max_kcl:.3e}")
    if r.max_kvl_a > KVL_TOL:
        failures.append(f"KVL_A residual exceeded tolerance: {r.max_kvl_a:.3e}")
    if r.max_kvl_b > KVL_TOL:
        failures.append(f"KVL_B residual exceeded tolerance: {r.max_kvl_b:.3e}")

    if r.oscillation_detected:
        failures.append("unstable voltage-gap oscillation detected")

    if cfg.soc_a_pct == cfg.soc_b_pct:
        # Case A: expect near-zero equalization current
        if r.initial_current_mag_a > 0.01:
            failures.append(
                f"Case A: non-trivial equalization current at equal SOC: "
                f"initial_mag={r.initial_current_mag_a:.6f} A"
            )
    else:
        # Cases B/C/D: expect equalization
        if not r.equalization_observed:
            failures.append("no opposite-sign equalization current despite voltage mismatch")
        if abs(r.initial_vgap_v) > 1e-9 and not r.vgap_decreased:
            failures.append(
                f"voltage gap did not decrease: {r.initial_vgap_v:.9f} -> {r.final_vgap_v:.9f}"
            )
        if r.initial_current_mag_a > SIGN_TOL and not r.current_decreased:
            failures.append(
                f"current magnitude did not decrease: {r.initial_current_mag_a:.6f} -> {r.final_current_mag_a:.6f}"
            )

    r.failure_reasons = failures
    r.passed = len(failures) == 0


# ─── scaling check across B/C/D ───────────────────────────────────────────────

def _check_scaling(results_by_id: dict[str, CaseResult]) -> tuple[bool, str]:
    """Initial current magnitude must scale with initial voltage gap: D > B > C."""
    try:
        mag_c = results_by_id["C"].initial_current_mag_a
        mag_b = results_by_id["B"].initial_current_mag_a
        mag_d = results_by_id["D"].initial_current_mag_a
        if mag_d > mag_b > mag_c:
            return True, f"|I_D|={mag_d:.6f} > |I_B|={mag_b:.6f} > |I_C|={mag_c:.6f}"
        return False, (
            f"scaling violated: |I_D|={mag_d:.6f}, "
            f"|I_B|={mag_b:.6f}, |I_C|={mag_c:.6f}"
        )
    except KeyError:
        return False, "one or more cases missing for scaling check"


# ─── writers ──────────────────────────────────────────────────────────────────

_FIELDS = [
    "case_id", "step_index", "time_s",
    "va_v", "vb_v", "voltage_gap_v",
    "ia_a", "ib_a", "current_magnitude_a",
    "ipack_a", "vbus_v",
    "kcl_residual_a", "kvl_residual_a_v", "kvl_residual_b_v",
    "soc_a_pct", "soc_b_pct", "soc_gap_pct",
    "sign_opposite",
]


def _write_csv(path: Path, case_results: list[CaseResult]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=_FIELDS)
        w.writeheader()
        for cr in case_results:
            for row in cr.trace:
                w.writerow(row.__dict__)


def _write_report(path: Path, case_results: list[CaseResult],
                  scaling_ok: bool, scaling_note: str,
                  overall: str) -> None:
    lines: list[str] = [
        "# Gate N7: Physical Equalization Behavior Validation Report",
        "",
        "## Validation Goal",
        "Confirm that equalization behavior is physically plausible across four",
        "mismatch scenarios using voltage-domain metrics only.",
        "SOC-based conclusions are prohibited.",
        "",
        "## Sign Convention",
        "- `Ia > 0`: Cell A discharges into bus.",
        "- `Ia < 0`: Cell A charges from bus.",
        "- At `Ipack = 0`, `Va > Vb` => `Ia > 0`, `Ib < 0`.",
        "",
        "## Primary Pass Criteria",
        "1. Equalization current magnitude scales with initial voltage mismatch (D > B > C).",
        "2. Voltage gap decreases over the run for mismatch cases.",
        "3. Current magnitude decreases as equilibrium is approached.",
        "4. KCL/KVL residuals remain near zero.",
        "5. No unstable oscillation in voltage gap.",
        "6. Case A (equal SOC) produces near-zero equalization current.",
        "",
        "## Case Summary",
        "",
        "| Case | SOC_A | SOC_B | initial vgap | final vgap | initial |I| | final |I| | eq observed | PASS/FAIL |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for cr in case_results:
        c = cr.cfg
        verdict = "PASS" if cr.passed else "FAIL"
        lines.append(
            f"| {c.case_id} | {c.soc_a_pct:.0f}% | {c.soc_b_pct:.0f}%"
            f" | {cr.initial_vgap_v:.9f}"
            f" | {cr.final_vgap_v:.9f}"
            f" | {cr.initial_current_mag_a:.6f}"
            f" | {cr.final_current_mag_a:.6f}"
            f" | {cr.equalization_observed}"
            f" | {verdict} |"
        )

    lines += [
        "",
        "## Scaling Check (B/C/D)",
        f"- Result: {'PASS' if scaling_ok else 'FAIL'}",
        f"- {scaling_note}",
        "",
        "## Residual Summary",
        "",
        "| Case | max KCL | max KVL_A | max KVL_B | oscillation |",
        "|---|---|---|---|---|",
    ]
    for cr in case_results:
        lines.append(
            f"| {cr.cfg.case_id}"
            f" | {cr.max_kcl:.3e}"
            f" | {cr.max_kvl_a:.3e}"
            f" | {cr.max_kvl_b:.3e}"
            f" | {cr.oscillation_detected} |"
        )

    lines += ["", "## Per-Case Details"]
    for cr in case_results:
        verdict = "PASS" if cr.passed else "FAIL"
        lines += [
            f"### Case {cr.cfg.case_id}: SOC_A={cr.cfg.soc_a_pct:.0f}%, SOC_B={cr.cfg.soc_b_pct:.0f}%",
            f"- Result: **{verdict}**",
            f"- Initial voltage gap: {cr.initial_vgap_v:.9f} V",
            f"- Final voltage gap: {cr.final_vgap_v:.9f} V",
            f"- Initial current magnitude: {cr.initial_current_mag_a:.6f} A",
            f"- Final current magnitude: {cr.final_current_mag_a:.6f} A",
            f"- Voltage gap decreased: {cr.vgap_decreased}",
            f"- Current decreased: {cr.current_decreased}",
            f"- Equalization observed: {cr.equalization_observed}",
            f"- Oscillation detected: {cr.oscillation_detected}",
            f"- Wrapper error: {cr.wrapper_error}",
            f"- max KCL: {cr.max_kcl:.3e} A",
            f"- max KVL_A: {cr.max_kvl_a:.3e} V",
            f"- max KVL_B: {cr.max_kvl_b:.3e} V",
        ]
        if cr.failure_reasons:
            lines.append("- Failure reasons:")
            for fr in cr.failure_reasons:
                lines.append(f"  - {fr}")
        lines.append("")

    lines += [
        "## Overall Result",
        f"**{overall}**",
        "",
        "## Interpretation",
    ]
    if overall == "PASS":
        lines += [
            "Equalization behavior is physically plausible in the voltage domain:",
            "- Current magnitude scales with initial voltage mismatch across cases.",
            "- Voltage gap decreases as cells approach equilibrium.",
            "- Current magnitude decreases as voltage gap narrows.",
            "- KCL/KVL residuals remain near machine precision.",
            "- No unstable oscillation observed.",
            "",
            "This validates the Sequence A adapter coupling produces",
            "electrically consistent equalization behavior across a range of mismatch magnitudes.",
        ]
    else:
        lines += [
            "One or more cases failed. See per-case failure reasons above.",
        ]

    lines += [
        "",
        "## Limitations",
        "- Isolated PoC only. Not production pack validation.",
        "- Voltage-domain analysis only; SOC conclusions not drawn.",
        "- Large mismatch (Case D) may produce high branch currents;",
        "  PyBaMM DFN step failures are handled gracefully (state preserved).",
        "- Contact resistance values are fixed at 0.1 ohm symmetric.",
    ]

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ─── main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    root = ROOT
    csv_path    = root / "physical_equalization_validation.csv"
    report_path = root / "physical_equalization_validation_report.md"

    cases = [
        CaseConfig("A", soc_a_pct=80.0, soc_b_pct=80.0),
        CaseConfig("B", soc_a_pct=100.0, soc_b_pct=80.0),
        CaseConfig("C", soc_a_pct=55.0, soc_b_pct=50.0),
        CaseConfig("D", soc_a_pct=100.0, soc_b_pct=20.0),
    ]

    results: list[CaseResult] = []
    for cfg in cases:
        print(f"Running Case {cfg.case_id} "
              f"(SOC_A={cfg.soc_a_pct:.0f}%, SOC_B={cfg.soc_b_pct:.0f}%) ...", flush=True)
        cr = _run_case(cfg)
        verdict = "PASS" if cr.passed else "FAIL"
        print(
            f"  -> {verdict}  vgap {cr.initial_vgap_v:.6f}->{cr.final_vgap_v:.6f}"
            f"  |I|: {cr.initial_current_mag_a:.4f}->{cr.final_current_mag_a:.4f}"
            f"  max_kcl={cr.max_kcl:.2e}"
        )
        results.append(cr)

    by_id = {cr.cfg.case_id: cr for cr in results}
    scaling_ok, scaling_note = _check_scaling(by_id)
    if not scaling_ok:
        print(f"  [SCALING] {scaling_note}")

    per_case_pass = all(cr.passed for cr in results)
    overall = "PASS" if (per_case_pass and scaling_ok) else "FAIL"

    _write_csv(csv_path, results)
    _write_report(report_path, results, scaling_ok, scaling_note, overall)

    print(f"\noverall={overall}")
    print(f"csv={csv_path}")
    print(f"report={report_path}")


if __name__ == "__main__":
    main()
