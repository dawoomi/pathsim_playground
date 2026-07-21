"""N12 intentional rest-equalization excitation test.

Diagnostic-only targeted test to observe rest-period equalization behavior by
introducing initial SOC mismatch between two DFN cells.

Configuration:
- Cell A initial SOC: 60%
- Cell B initial SOC: 58%
- Backend: PyBaMM DFN (Chen2020)
- Equal contact resistances
- Rest duration: 1800 s

Outputs:
- n12_rest_equalization_summary.csv
- n12_rest_equalization_plots.png
- n12_rest_equalization_report.md
"""

from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pathsim import Connection, Simulation
from pathsim.blocks import Constant

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pybamm_cell_model import PyBaMMCellModel
from sequence_a_pack_block import SequenceAPackBlock
from simulation_engine import UPPER_VOLTAGE_CUTOFF_KEY


@dataclass
class Row:
    time_s: float
    phase: str
    cycle_index: int
    ia_a: float
    ib_a: float
    ipack_a: float
    va_v: float
    vb_v: float
    vbus_v: float
    delta_v_mv: float
    soc_a_pct: float
    soc_b_pct: float
    soc_gap_pct: float
    kcl_residual_a: float
    kvl_residual_a_v: float
    kvl_residual_b_v: float
    wrapper_err: bool


@dataclass
class RestSegmentSummary:
    segment_id: str
    phase: str
    rest_start_time_s: float
    rest_end_time_s: float
    delta_v_start_mv: float
    delta_v_end_mv: float
    abs_delta_v_reduction_mv: float
    ia_mean_a: float
    ib_mean_a: float
    ia_peak_abs_a: float
    ib_peak_abs_a: float
    soc_gap_start_pct: float
    soc_gap_end_pct: float
    equalization_direction_consistent: bool
    kcl_peak_abs_a: float
    kvl_a_peak_abs_v: float
    kvl_b_peak_abs_v: float
    wrapper_err_count: int


def _build_system() -> tuple[Simulation, Constant, SequenceAPackBlock]:
    """Create Sequence A system with intentional SOC mismatch."""
    # Keep same headroom policy as N11 validations.
    parameter_overrides = {UPPER_VOLTAGE_CUTOFF_KEY: 4.30}

    cell_a = PyBaMMCellModel(
        capacity_ah=3.0,
        initial_soc_pct=60.0,
        parameter_set="Chen2020",
        parameter_overrides=parameter_overrides,
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=2.7,
        initial_soc_pct=58.0,
        parameter_set="Chen2020",
        parameter_overrides=parameter_overrides,
    )

    pack = SequenceAPackBlock(
        cell_a,
        cell_b,
        rc_a_ohm=0.10,
        rc_b_ohm=0.10,
    )
    source = Constant(0.0)  # rest-only excitation
    sim = Simulation(
        blocks=[source, pack],
        connections=[Connection(source[0], pack[0])],
        dt=10.0,
        log=False,
    )
    sim.reset(0.0)
    return sim, source, pack


def _run_rest_only(duration_s: float = 1800.0, dt_s: float = 10.0) -> list[Row]:
    """Run rest-only excitation from mismatched initial SOC."""
    sim, source, pack = _build_system()
    source.value = 0.0

    n_steps = int(duration_s / dt_s)
    elapsed = 0.0
    trace: list[Row] = []

    for _ in range(n_steps):
        sim.timestep(dt=dt_s, adaptive=False)
        elapsed += dt_s

        ia = float(pack.outputs[0])
        ib = float(pack.outputs[1])
        va = float(pack.cell_a.get_voltage())
        vb = float(pack.cell_b.get_voltage())
        soc_a = float(pack.outputs[2])
        soc_b = float(pack.outputs[3])

        trace.append(
            Row(
                time_s=elapsed,
                phase="rest_excitation",
                cycle_index=1,
                ia_a=ia,
                ib_a=ib,
                ipack_a=ia + ib,
                va_v=va,
                vb_v=vb,
                vbus_v=0.5 * (va + vb),
                delta_v_mv=(va - vb) * 1000.0,
                soc_a_pct=soc_a,
                soc_b_pct=soc_b,
                soc_gap_pct=soc_a - soc_b,
                kcl_residual_a=float(pack.last_kcl_residual),
                kvl_residual_a_v=float(pack.last_kvl_residual_a),
                kvl_residual_b_v=float(pack.last_kvl_residual_b),
                wrapper_err=bool(pack.last_wrapper_err),
            )
        )

    return trace


def _summarize_segment(rows: list[Row]) -> RestSegmentSummary:
    """Create summary metrics for the single rest segment."""
    first = rows[0]
    last = rows[-1]

    ia = np.array([r.ia_a for r in rows], dtype=float)
    ib = np.array([r.ib_a for r in rows], dtype=float)
    dv = np.array([r.delta_v_mv for r in rows], dtype=float)

    # Equalization direction consistency:
    # If Va > Vb, current should tend to flow out of A into B.
    # With our sign convention, equalization implies Ia and Ib opposite-signed.
    opposite_sign_ratio = np.mean((ia * ib) < 0.0)
    non_trivial_current = np.mean((np.abs(ia) + np.abs(ib)) > 1e-6)
    direction_consistent = bool(opposite_sign_ratio > 0.7 and non_trivial_current > 0.5)

    return RestSegmentSummary(
        segment_id="seg1",
        phase="rest_excitation",
        rest_start_time_s=first.time_s,
        rest_end_time_s=last.time_s,
        delta_v_start_mv=first.delta_v_mv,
        delta_v_end_mv=last.delta_v_mv,
        abs_delta_v_reduction_mv=abs(first.delta_v_mv) - abs(last.delta_v_mv),
        ia_mean_a=float(np.mean(ia)),
        ib_mean_a=float(np.mean(ib)),
        ia_peak_abs_a=float(np.max(np.abs(ia))),
        ib_peak_abs_a=float(np.max(np.abs(ib))),
        soc_gap_start_pct=first.soc_gap_pct,
        soc_gap_end_pct=last.soc_gap_pct,
        equalization_direction_consistent=direction_consistent,
        kcl_peak_abs_a=float(np.max(np.abs([r.kcl_residual_a for r in rows]))),
        kvl_a_peak_abs_v=float(np.max(np.abs([r.kvl_residual_a_v for r in rows]))),
        kvl_b_peak_abs_v=float(np.max(np.abs([r.kvl_residual_b_v for r in rows]))),
        wrapper_err_count=int(np.sum([1 if r.wrapper_err else 0 for r in rows])),
    )


def _write_summary_csv(path: Path, summary: RestSegmentSummary) -> None:
    fields = [
        "segment_id",
        "phase",
        "rest_start_time_s",
        "rest_end_time_s",
        "delta_v_start_mv",
        "delta_v_end_mv",
        "abs_delta_v_reduction_mv",
        "ia_mean_a",
        "ib_mean_a",
        "ia_peak_abs_a",
        "ib_peak_abs_a",
        "soc_gap_start_pct",
        "soc_gap_end_pct",
        "equalization_direction_consistent",
        "kcl_peak_abs_a",
        "kvl_a_peak_abs_v",
        "kvl_b_peak_abs_v",
        "wrapper_err_count",
    ]
    with path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=fields)
        writer.writeheader()
        writer.writerow(
            {
                "segment_id": summary.segment_id,
                "phase": summary.phase,
                "rest_start_time_s": f"{summary.rest_start_time_s:.1f}",
                "rest_end_time_s": f"{summary.rest_end_time_s:.1f}",
                "delta_v_start_mv": f"{summary.delta_v_start_mv:.6f}",
                "delta_v_end_mv": f"{summary.delta_v_end_mv:.6f}",
                "abs_delta_v_reduction_mv": f"{summary.abs_delta_v_reduction_mv:.6f}",
                "ia_mean_a": f"{summary.ia_mean_a:.9f}",
                "ib_mean_a": f"{summary.ib_mean_a:.9f}",
                "ia_peak_abs_a": f"{summary.ia_peak_abs_a:.9f}",
                "ib_peak_abs_a": f"{summary.ib_peak_abs_a:.9f}",
                "soc_gap_start_pct": f"{summary.soc_gap_start_pct:.6f}",
                "soc_gap_end_pct": f"{summary.soc_gap_end_pct:.6f}",
                "equalization_direction_consistent": summary.equalization_direction_consistent,
                "kcl_peak_abs_a": f"{summary.kcl_peak_abs_a:.3e}",
                "kvl_a_peak_abs_v": f"{summary.kvl_a_peak_abs_v:.3e}",
                "kvl_b_peak_abs_v": f"{summary.kvl_b_peak_abs_v:.3e}",
                "wrapper_err_count": summary.wrapper_err_count,
            }
        )


def _plot(path: Path, rows: list[Row]) -> None:
    t = np.array([r.time_s for r in rows], dtype=float)
    va = np.array([r.va_v for r in rows], dtype=float)
    vb = np.array([r.vb_v for r in rows], dtype=float)
    dv = np.array([r.delta_v_mv for r in rows], dtype=float)
    ia = np.array([r.ia_a for r in rows], dtype=float)
    ib = np.array([r.ib_a for r in rows], dtype=float)
    soc_a = np.array([r.soc_a_pct for r in rows], dtype=float)
    soc_b = np.array([r.soc_b_pct for r in rows], dtype=float)
    soc_gap = soc_a - soc_b

    # Entry/exit windows for spike diagnostics
    n_zoom = min(12, len(t))

    fig, axes = plt.subplots(6, 1, figsize=(14, 19), sharex=True)

    axes[0].plot(t, va, color="tab:red", lw=1.2, label="Va")
    axes[0].plot(t, vb, color="tab:blue", lw=1.2, label="Vb")
    axes[0].set_ylabel("Voltage [V]")
    axes[0].set_title("N12 Rest Excitation: Va and Vb vs time")
    axes[0].grid(alpha=0.25)
    axes[0].legend()

    axes[1].plot(t, dv, color="tab:purple", lw=1.2)
    axes[1].axhline(0.0, color="k", ls=":", lw=0.8)
    axes[1].set_ylabel("Va - Vb [mV]")
    axes[1].set_title("Voltage mismatch during rest")
    axes[1].grid(alpha=0.25)

    axes[2].plot(t, ia * 1000.0, color="tab:red", lw=1.2, label="Ia")
    axes[2].plot(t, ib * 1000.0, color="tab:blue", lw=1.2, label="Ib")
    axes[2].axhline(0.0, color="k", ls=":", lw=0.8)
    axes[2].set_ylabel("Branch current [mA]")
    axes[2].set_title("Branch currents during rest (equalization current)")
    axes[2].grid(alpha=0.25)
    axes[2].legend()

    axes[3].plot(t, soc_a, color="tab:red", lw=1.2, label="SOC_A")
    axes[3].plot(t, soc_b, color="tab:blue", lw=1.2, label="SOC_B")
    axes[3].set_ylabel("SOC [%]")
    axes[3].set_title("SOC trajectories")
    axes[3].grid(alpha=0.25)
    axes[3].legend()

    axes[4].plot(t, soc_gap, color="tab:green", lw=1.2)
    axes[4].axhline(0.0, color="k", ls=":", lw=0.8)
    axes[4].set_ylabel("SOC_A - SOC_B [%]")
    axes[4].set_title("SOC gap evolution")
    axes[4].grid(alpha=0.25)

    axes[5].plot(t[:n_zoom], ia[:n_zoom] * 1000.0, color="tab:red", lw=1.2, label="Ia entry")
    axes[5].plot(t[:n_zoom], ib[:n_zoom] * 1000.0, color="tab:blue", lw=1.2, label="Ib entry")
    axes[5].plot(t[-n_zoom:], ia[-n_zoom:] * 1000.0, color="tab:red", lw=1.2, ls="--", label="Ia exit")
    axes[5].plot(t[-n_zoom:], ib[-n_zoom:] * 1000.0, color="tab:blue", lw=1.2, ls="--", label="Ib exit")
    axes[5].axhline(0.0, color="k", ls=":", lw=0.8)
    axes[5].set_ylabel("Current [mA]")
    axes[5].set_xlabel("Time [s]")
    axes[5].set_title("Rest entry/exit zoom (spike check)")
    axes[5].grid(alpha=0.25)
    axes[5].legend(ncol=2, fontsize=9)

    fig.tight_layout()
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)


def _write_report(path: Path, summary: RestSegmentSummary, rows: list[Row]) -> None:
    ia = np.array([r.ia_a for r in rows], dtype=float)
    ib = np.array([r.ib_a for r in rows], dtype=float)
    ip = np.array([r.ipack_a for r in rows], dtype=float)
    dv = np.array([r.delta_v_mv for r in rows], dtype=float)

    # Cross-charging evidence: opposite branch current signs while pack current ~0
    opposite_ratio = float(np.mean((ia * ib) < 0.0))
    pack_zero_ratio = float(np.mean(np.abs(ip) < 1e-6))

    # Spike metric: compare first/last sample peaks against median absolute current
    med_abs_i = float(np.median(np.abs(np.concatenate([ia, ib]))))
    edge_abs_i = float(np.max(np.abs(np.concatenate([ia[:3], ib[:3], ia[-3:], ib[-3:]]))))
    spike_domination = bool(edge_abs_i > max(20.0 * med_abs_i, 5e-4))

    d = []
    d.append("# N12 Rest Equalization Excitation Report")
    d.append("")
    d.append("## Purpose")
    d.append("Targeted excitation test to intentionally create cell imbalance and observe rest-phase equalization.")
    d.append("This is a diagnostic-only test, not an aging or policy-qualification run.")
    d.append("")
    d.append("## Configuration")
    d.append("- Backend: PyBaMM DFN (Chen2020)")
    d.append("- Initial SOC: Cell A = 60%, Cell B = 58%")
    d.append("- Contact resistances: Rc_A = Rc_B = 0.10 ohm")
    d.append("- Mode: Rest-only excitation (Option A)")
    d.append("- Rest duration: 1800 s, dt = 10 s")
    d.append("")
    d.append("## Segment Summary")
    d.append(f"- delta_v_start_mv: {summary.delta_v_start_mv:+.6f}")
    d.append(f"- delta_v_end_mv: {summary.delta_v_end_mv:+.6f}")
    d.append(f"- abs_delta_v_reduction_mv: {summary.abs_delta_v_reduction_mv:+.6f}")
    d.append(f"- ia_mean_a: {summary.ia_mean_a:+.9f}")
    d.append(f"- ib_mean_a: {summary.ib_mean_a:+.9f}")
    d.append(f"- ia_peak_abs_a: {summary.ia_peak_abs_a:.9f}")
    d.append(f"- ib_peak_abs_a: {summary.ib_peak_abs_a:.9f}")
    d.append(f"- soc_gap_start_pct: {summary.soc_gap_start_pct:+.6f}")
    d.append(f"- soc_gap_end_pct: {summary.soc_gap_end_pct:+.6f}")
    d.append(f"- equalization_direction_consistent: {summary.equalization_direction_consistent}")
    d.append("")
    d.append("## Acceptance Criteria Check")

    c1 = abs(summary.delta_v_start_mv) > 1e-3
    c2 = summary.abs_delta_v_reduction_mv > 0.0
    c3 = (summary.ia_peak_abs_a > 1e-6 and summary.ib_peak_abs_a > 1e-6 and opposite_ratio > 0.7)
    c4 = (not spike_domination)

    d.append(f"1. Non-zero ΔV at rest start: {c1}")
    d.append(f"2. |ΔV| reduces during rest: {c2}")
    d.append(f"3. Rest branch currents non-zero and opposite-signed: {c3}")
    d.append(f"4. No dominant entry/exit numerical spikes: {c4}")
    d.append("")
    d.append("## Interpretation: DFN Relaxation vs Inter-Cell Cross-Charging")
    if c3:
        d.append(
            "Opposite-signed branch currents with near-zero pack current indicate inter-cell cross-charging "
            "(circulating equalization current) is present during rest."
        )
    else:
        d.append(
            "Branch currents are too small and/or not consistently opposite-signed, so observed behavior is "
            "dominated by DFN internal relaxation rather than measurable inter-cell cross-charging."
        )

    d.append(f"- Opposite-sign ratio (Ia*Ib < 0): {opposite_ratio:.3f}")
    d.append(f"- Near-zero pack current ratio (|Ipack| < 1e-6 A): {pack_zero_ratio:.3f}")
    d.append(f"- Max |I_edge| / median |I_rest|: {edge_abs_i / (med_abs_i + 1e-15):.2f}")
    d.append("")

    d.append("## Numerical Health")
    d.append(f"- max |KCL|: {summary.kcl_peak_abs_a:.3e} A")
    d.append(f"- max |KVL_A|: {summary.kvl_a_peak_abs_v:.3e} V")
    d.append(f"- max |KVL_B|: {summary.kvl_b_peak_abs_v:.3e} V")
    d.append(f"- wrapper_err_count: {summary.wrapper_err_count}")
    d.append("")

    if all([c1, c2, c3, c4]):
        verdict = "PASS"
    else:
        verdict = "PARTIAL / DIAGNOSTIC"

    d.append("## Verdict")
    d.append(verdict)
    d.append("")
    d.append("## Artifacts")
    d.append("- n12_rest_equalization_summary.csv")
    d.append("- n12_rest_equalization_plots.png")
    d.append("- n12_rest_equalization_report.md")

    path.write_text("\n".join(d) + "\n", encoding="utf-8")


def main() -> None:
    print("[N12] Running intentional rest-equalization excitation test...")
    rows = _run_rest_only(duration_s=1800.0, dt_s=10.0)

    summary = _summarize_segment(rows)

    _write_summary_csv(ROOT / "n12_rest_equalization_summary.csv", summary)
    _plot(ROOT / "n12_rest_equalization_plots.png", rows)
    _write_report(ROOT / "n12_rest_equalization_report.md", summary, rows)

    print("[N12] Completed.")
    print(f"[N12] delta_v_start_mv={summary.delta_v_start_mv:+.6f}")
    print(f"[N12] delta_v_end_mv={summary.delta_v_end_mv:+.6f}")
    print(f"[N12] abs_delta_v_reduction_mv={summary.abs_delta_v_reduction_mv:+.6f}")
    print(f"[N12] ia_peak_abs_a={summary.ia_peak_abs_a:.9f}")
    print(f"[N12] ib_peak_abs_a={summary.ib_peak_abs_a:.9f}")


if __name__ == "__main__":
    main()
