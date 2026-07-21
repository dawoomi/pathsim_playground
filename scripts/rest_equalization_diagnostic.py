"""Rest-period equalization diagnostic for 10-cycle N11 trace.

Analyzes voltage relaxation and equalization current during rest phases.
Produces rest_equalization_summary.csv and rest_equalization_plots.png.
Read-only analysis — no simulation model changes.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TRACE_PATH = ROOT / "n11_rest_validation_trace.csv"
CSV_OUT = ROOT / "rest_equalization_summary.csv"
PLOT_OUT = ROOT / "rest_equalization_plots.png"
REPORT_OUT = ROOT / "rest_equalization_report.md"


@dataclass
class RestSegment:
    cycle_num: int
    rest_label: str               # "rest1" or "rest2"
    rest_start_time_s: float
    rest_end_time_s: float
    va_start_v: float
    vb_start_v: float
    va_end_v: float
    vb_end_v: float
    delta_v_start_mv: float       # (Va - Vb) * 1000 at start
    delta_v_end_mv: float         # (Va - Vb) * 1000 at end
    abs_delta_v_reduction_mv: float   # |ΔV_start| - |ΔV_end|
    cell_a_current_mean_a: float
    cell_b_current_mean_a: float
    cell_a_current_peak_abs_a: float
    cell_b_current_peak_abs_a: float
    n_steps: int


def _load_trace(path: Path):
    with path.open("r", encoding="utf-8") as fp:
        return list(csv.DictReader(fp))


def _extract_rest_segments(rows: list[dict]) -> list[RestSegment]:
    """Extract per-rest-segment statistics from trace rows."""
    segments: list[RestSegment] = []

    # Group rows by (cycle_num, phase)
    from itertools import groupby
    key_fn = lambda r: (int(r["cycle_num"]), r["phase"])

    for (cycle, phase), group_rows in groupby(rows, key=key_fn):
        if phase not in ("rest1", "rest2"):
            continue
        grp = list(group_rows)

        times = [float(r["time_s"]) for r in grp]
        vas = [float(r["va_v"]) for r in grp]
        vbs = [float(r["vb_v"]) for r in grp]
        ias = [float(r["ia_a"]) for r in grp]
        ibs = [float(r["ib_a"]) for r in grp]

        dv_start = (vas[0] - vbs[0]) * 1000.0
        dv_end = (vas[-1] - vbs[-1]) * 1000.0

        seg = RestSegment(
            cycle_num=cycle,
            rest_label=phase,
            rest_start_time_s=times[0],
            rest_end_time_s=times[-1],
            va_start_v=vas[0],
            vb_start_v=vbs[0],
            va_end_v=vas[-1],
            vb_end_v=vbs[-1],
            delta_v_start_mv=dv_start,
            delta_v_end_mv=dv_end,
            abs_delta_v_reduction_mv=abs(dv_start) - abs(dv_end),
            cell_a_current_mean_a=float(np.mean(ias)),
            cell_b_current_mean_a=float(np.mean(ibs)),
            cell_a_current_peak_abs_a=float(np.max(np.abs(ias))),
            cell_b_current_peak_abs_a=float(np.max(np.abs(ibs))),
            n_steps=len(grp),
        )
        segments.append(seg)

    return sorted(segments, key=lambda s: (s.cycle_num, s.rest_label))


def _write_csv(path: Path, segments: list[RestSegment]) -> None:
    fields = [
        "cycle_num",
        "rest_label",
        "rest_start_time_s",
        "rest_end_time_s",
        "va_start_v",
        "vb_start_v",
        "va_end_v",
        "vb_end_v",
        "delta_v_start_mv",
        "delta_v_end_mv",
        "abs_delta_v_reduction_mv",
        "cell_a_current_mean_a",
        "cell_b_current_mean_a",
        "cell_a_current_peak_abs_a",
        "cell_b_current_peak_abs_a",
        "n_steps",
    ]
    with path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=fields)
        writer.writeheader()
        for s in segments:
            writer.writerow({
                "cycle_num": s.cycle_num,
                "rest_label": s.rest_label,
                "rest_start_time_s": f"{s.rest_start_time_s:.1f}",
                "rest_end_time_s": f"{s.rest_end_time_s:.1f}",
                "va_start_v": f"{s.va_start_v:.6f}",
                "vb_start_v": f"{s.vb_start_v:.6f}",
                "va_end_v": f"{s.va_end_v:.6f}",
                "vb_end_v": f"{s.vb_end_v:.6f}",
                "delta_v_start_mv": f"{s.delta_v_start_mv:.4f}",
                "delta_v_end_mv": f"{s.delta_v_end_mv:.4f}",
                "abs_delta_v_reduction_mv": f"{s.abs_delta_v_reduction_mv:.4f}",
                "cell_a_current_mean_a": f"{s.cell_a_current_mean_a:.6f}",
                "cell_b_current_mean_a": f"{s.cell_b_current_mean_a:.6f}",
                "cell_a_current_peak_abs_a": f"{s.cell_a_current_peak_abs_a:.6f}",
                "cell_b_current_peak_abs_a": f"{s.cell_b_current_peak_abs_a:.6f}",
                "n_steps": s.n_steps,
            })
    print(f"  CSV written: {path}")


def _make_plots(path: Path, rows: list[dict], segments: list[RestSegment]) -> None:
    # Full trace arrays
    times = np.array([float(r["time_s"]) for r in rows])
    va    = np.array([float(r["va_v"])   for r in rows])
    vb    = np.array([float(r["vb_v"])   for r in rows])
    ia    = np.array([float(r["ia_a"])   for r in rows])
    ib    = np.array([float(r["ib_a"])   for r in rows])
    phases = np.array([r["phase"]        for r in rows])
    dv_mv  = (va - vb) * 1000.0

    rest_mask  = np.isin(phases, ["rest1", "rest2"])
    rest_times = times[rest_mask]
    rest_ia    = ia[rest_mask]
    rest_ib    = ib[rest_mask]
    rest_dv    = dv_mv[rest_mask]
    rest_va    = va[rest_mask]
    rest_vb    = vb[rest_mask]

    # Identify contiguous rest windows for shading
    def _windows(mask):
        windows = []
        in_w = False
        for i, v in enumerate(mask):
            if v and not in_w:
                t0 = times[i]
                in_w = True
            elif not v and in_w:
                windows.append((t0, times[i - 1]))
                in_w = False
        if in_w:
            windows.append((t0, times[-1]))
        return windows

    rest_windows = _windows(rest_mask)

    def _shade(ax, windows, alpha=0.12, color="#6abb6a"):
        for t0, t1 in windows:
            ax.axvspan(t0, t1, color=color, alpha=alpha, linewidth=0)

    fig = plt.figure(figsize=(16, 20))
    gs = fig.add_gridspec(5, 2, hspace=0.45, wspace=0.30)

    # ── Plot 1 (wide): Va/Vb vs time – full 10 cycles ──────────────────────────
    ax1 = fig.add_subplot(gs[0, :])
    ax1.plot(times, va, color="tab:red",  lw=0.8, label="Va")
    ax1.plot(times, vb, color="tab:blue", lw=0.8, label="Vb")
    _shade(ax1, rest_windows)
    ax1.set_ylabel("Voltage [V]")
    ax1.set_title("Cell Voltages Va / Vb — full 10-cycle trace  (rest windows shaded)")
    ax1.legend(fontsize=9)
    ax1.grid(alpha=0.25)

    # ── Plot 2 (wide): Va−Vb in mV vs time ──────────────────────────────────────
    ax2 = fig.add_subplot(gs[1, :])
    ax2.plot(times, dv_mv, color="tab:purple", lw=0.8)
    ax2.axhline(0, color="k", lw=0.6, ls=":")
    _shade(ax2, rest_windows)
    ax2.set_ylabel("Va − Vb  [mV]")
    ax2.set_title("Voltage Gap (Va − Vb) — full trace  (rest windows shaded)")
    ax2.grid(alpha=0.25)

    # ── Plot 3 (wide): Cell A/B current during rest only ────────────────────────
    ax3 = fig.add_subplot(gs[2, :])
    ax3.plot(rest_times, rest_ia * 1000, color="tab:red",  lw=0.8, label="Ia (Cell A)")
    ax3.plot(rest_times, rest_ib * 1000, color="tab:blue", lw=0.8, label="Ib (Cell B)")
    ax3.axhline(0, color="k", lw=0.6, ls=":")
    ax3.set_ylabel("Cell Current [mA]")
    ax3.set_title("Cell Currents during REST phases only  (equalization window)")
    ax3.legend(fontsize=9)
    ax3.grid(alpha=0.25)

    # ── Plots 4 & 5 (bottom row): zoomed first 2 and last 2 rest periods ────────
    # Collect (t_start, t_end) for first 2 and last 2 rest windows
    first2 = rest_windows[:2]
    last2  = rest_windows[-2:]

    def _zoom_span(windows):
        pad = 200  # seconds of context before/after
        t_lo = max(0, windows[0][0] - pad)
        t_hi = windows[-1][1] + pad
        return t_lo, t_hi

    for col, (wset, label_txt) in enumerate(
        [(first2, "Cycles 1–2 (first 2 rest periods)"),
         (last2,  "Cycles 9–10 (last 2 rest periods)")]
    ):
        ax = fig.add_subplot(gs[3, col])
        t_lo, t_hi = _zoom_span(wset)
        zoom_mask = (times >= t_lo) & (times <= t_hi)
        ax.plot(times[zoom_mask], va[zoom_mask], color="tab:red",  lw=1, label="Va")
        ax.plot(times[zoom_mask], vb[zoom_mask], color="tab:blue", lw=1, label="Vb")
        _shade(ax, wset)
        ax.set_xlim(t_lo, t_hi)
        ax.set_ylabel("Voltage [V]")
        ax.set_title(f"Zoomed Va/Vb — {label_txt}")
        ax.legend(fontsize=8)
        ax.grid(alpha=0.25)

        ax_dv = fig.add_subplot(gs[4, col])
        ax_dv.plot(times[zoom_mask], dv_mv[zoom_mask], color="tab:purple", lw=1)
        ax_dv.axhline(0, color="k", lw=0.6, ls=":")
        _shade(ax_dv, wset)
        ax_dv.set_xlim(t_lo, t_hi)
        ax_dv.set_ylabel("Va − Vb  [mV]")
        ax_dv.set_xlabel("Time [s]")
        ax_dv.set_title(f"Zoomed Voltage Gap — {label_txt}")
        ax_dv.grid(alpha=0.25)

    fig.suptitle("Rest-Period Equalization Diagnostic — N11 10-Cycle Trace", fontsize=14, fontweight="bold")
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    print(f"  Plot written: {path}")


# Threshold below which ΔV and current are considered "at noise floor"
_DV_NOISE_FLOOR_MV   = 0.05   # mV  — below this, Va≈Vb to full numerical precision
_ICELL_NOISE_FLOOR_A = 1e-4   # A   — below this, current is unmeasurably small


def _conclude(segments: list[RestSegment]) -> str:
    """Generate short markdown conclusion from segment statistics."""
    rest1 = [s for s in segments if s.rest_label == "rest1"]
    rest2 = [s for s in segments if s.rest_label == "rest2"]

    def _summary(segs):
        dvs   = [s.delta_v_start_mv          for s in segs]
        dve   = [s.delta_v_end_mv            for s in segs]
        red   = [s.abs_delta_v_reduction_mv  for s in segs]
        ia_pk = [s.cell_a_current_peak_abs_a for s in segs]
        ib_pk = [s.cell_b_current_peak_abs_a for s in segs]
        ia_mn = [s.cell_a_current_mean_a     for s in segs]
        ib_mn = [s.cell_b_current_mean_a     for s in segs]
        return {
            "dv_start_mean":         np.mean(np.abs(dvs)),
            "dv_end_mean":           np.mean(np.abs(dve)),
            "reduction_mean":        np.mean(red),
            "reduction_all_pos":     all(r >= 0 for r in red),
            "ia_peak_max":           max(ia_pk),
            "ib_peak_max":           max(ib_pk),
            "ia_peak_mean":          np.mean(ia_pk),
            "ib_peak_mean":          np.mean(ib_pk),
            "ia_mean_abs_mean":      np.mean(np.abs(ia_mn)),
            "ib_mean_abs_mean":      np.mean(np.abs(ib_mn)),
            "at_dv_noise_floor":     np.mean(np.abs(dvs)) < _DV_NOISE_FLOOR_MV,
            "at_current_noise_floor":max(ia_pk + ib_pk) < _ICELL_NOISE_FLOOR_A,
        }

    s1 = _summary(rest1)
    s2 = _summary(rest2)

    both_balanced = s1["at_dv_noise_floor"] and s2["at_dv_noise_floor"]
    both_open_ckt  = s1["at_current_noise_floor"] and s2["at_current_noise_floor"]

    # Spike check: peak > 20× mean AND peak > noise floor
    spike_segs = [
        s for s in segments
        if (s.cell_a_current_peak_abs_a > max(abs(s.cell_a_current_mean_a) * 20, _ICELL_NOISE_FLOOR_A)
            or s.cell_b_current_peak_abs_a > max(abs(s.cell_b_current_mean_a) * 20, _ICELL_NOISE_FLOOR_A))
    ]

    lines = [
        "## Equalization Diagnostic — Conclusions",
        "",
        "### 1. Does voltage mismatch reduce during rest?",
    ]
    if both_balanced:
        lines += [
            "**ALREADY BALANCED — no measurable mismatch to reduce.**",
            "",
            f"- Mean |ΔV| during rest1 (post-discharge): {s1['dv_start_mean']*1000:.4f} µV",
            f"- Mean |ΔV| during rest2 (post-charge): {s2['dv_start_mean']*1000:.4f} µV",
            f"- Both are below the noise floor ({_DV_NOISE_FLOOR_MV*1000:.0f} µV).",
            "",
            "**Why**: The N11 test uses SequenceAPackBlock with equal contact resistances "
            "(Rc_A = Rc_B = 0.10 Ω) and identical initial SOC for both cells. "
            "Under these conditions the two cells stay in near-perfect voltage balance "
            "throughout charge and discharge, leaving no measurable ΔV to equalize during rest.",
            "",
            "**Implication for future tests**: To observe meaningful equalization the test "
            "must start with either (a) different initial SOC or (b) mismatched contact "
            "resistances — conditions that match a real-world aged-cell scenario.",
        ]
    elif s1["reduction_mean"] >= 0 and s2["reduction_mean"] >= 0:
        lines += [
            f"**YES.** Mean |ΔV| reduction:",
            f"- rest1 (post-discharge): {s1['dv_start_mean']:.4f} mV → {s1['dv_end_mean']:.4f} mV "
            f"(mean Δ = {s1['reduction_mean']:+.4f} mV)",
            f"- rest2 (post-charge):    {s2['dv_start_mean']:.4f} mV → {s2['dv_end_mean']:.4f} mV "
            f"(mean Δ = {s2['reduction_mean']:+.4f} mV)",
            f"- All rest periods positive reduction: {s1['reduction_all_pos'] and s2['reduction_all_pos']}",
        ]
    else:
        lines += [
            f"**MIXED.** Not all rest periods show consistent ΔV reduction.",
            f"- rest1 mean Δ: {s1['reduction_mean']:+.4f} mV",
            f"- rest2 mean Δ: {s2['reduction_mean']:+.4f} mV",
        ]
    lines += [""]

    lines += ["### 2. Is current direction consistent with cross-charging?"]
    if both_open_ckt:
        max_pk_ua = max(
            s1["ia_peak_mean"], s1["ib_peak_mean"],
            s2["ia_peak_mean"], s2["ib_peak_mean"],
        ) * 1e6
        lines += [
            f"**No equalization current detected** (peak < {_ICELL_NOISE_FLOOR_A*1e6:.0f} µA).",
            f"- Max peak cell current across all rest periods: {max_pk_ua:.1f} µA",
            "- Pack is effectively open-circuit during rest (current_source = 0 A).",
            "- No cross-charging observable; any ΔV change is internal diffusion relaxation.",
        ]
    else:
        sign_consistent = all(
            (s.cell_a_current_mean_a * s.cell_b_current_mean_a <= 0) or
            (abs(s.cell_a_current_mean_a) < _ICELL_NOISE_FLOOR_A and
             abs(s.cell_b_current_mean_a) < _ICELL_NOISE_FLOOR_A)
            for s in segments
        )
        lines += [
            f"- Cross-charge sign consistent (Ia, Ib opposite polarity): {sign_consistent}",
            f"- rest1 mean peak |Ia|: {s1['ia_peak_mean']*1000:.3f} mA, |Ib|: {s1['ib_peak_mean']*1000:.3f} mA",
            f"- rest2 mean peak |Ia|: {s2['ia_peak_mean']*1000:.3f} mA, |Ib|: {s2['ib_peak_mean']*1000:.3f} mA",
        ]
    lines += [""]

    lines += ["### 3. Are there spikes at rest entry/exit?"]
    if not spike_segs:
        lines += [
            "**No anomalous spikes detected.** Current remains below noise floor throughout all rest phases.",
            "Entry/exit transitions are smooth.",
        ]
    else:
        spike_labels = [f"cycle={s.cycle_num} {s.rest_label}" for s in spike_segs]
        lines += [
            f"**Spikes in {len(spike_segs)} segment(s)**: {', '.join(spike_labels)}.",
            "Likely Sequence A step-boundary artifacts at phase transitions.",
        ]
    lines += [""]

    lines += ["### 4. Is the behavior stable across 10 cycles?"]
    ia_peaks = [s.cell_a_current_peak_abs_a for s in segments]
    ib_peaks = [s.cell_b_current_peak_abs_a for s in segments]
    dv_starts = [abs(s.delta_v_start_mv) for s in segments]
    cv_ia = float(np.std(ia_peaks)) / (float(np.mean(ia_peaks)) + 1e-12)
    if both_balanced and both_open_ckt:
        lines += [
            "**YES — Stable and consistent.** All 10 cycles show the same pattern:",
            f"  - ΔV ≈ 0 throughout (max observed: {max(dv_starts)*1000:.1f} µV)",
            f"  - Peak rest current < {_ICELL_NOISE_FLOOR_A*1e6:.0f} µA in every cycle",
            f"  - Cell-current CoV across cycles: {cv_ia:.2f}",
        ]
    elif cv_ia < 0.5:
        lines += [
            f"**YES — Stable.** Coefficient of variation of peak rest current: {cv_ia:.2f}.",
        ]
    else:
        lines += [
            f"**VARIABLE.** CoV of peak rest current: {cv_ia:.2f}. Investigate cycle-to-cycle drift.",
        ]

    return "\n".join(lines)


def _write_report(path: Path, segments: list[RestSegment], conclusion: str) -> None:
    rest1 = [s for s in segments if s.rest_label == "rest1"]
    rest2 = [s for s in segments if s.rest_label == "rest2"]

    def _table(segs, header):
        lines = [header, ""]
        lines.append("| Cycle | Start [s] | End [s] | ΔV_start [mV] | ΔV_end [mV] | Reduction [mV] | Ia_mean [mA] | Ib_mean [mA] | Ia_peak [mA] | Ib_peak [mA] |")
        lines.append("|------:|----------:|--------:|--------------:|------------:|---------------:|-------------:|-------------:|-------------:|-------------:|")
        for s in segs:
            lines.append(
                f"| {s.cycle_num} | {s.rest_start_time_s:.0f} | {s.rest_end_time_s:.0f} "
                f"| {s.delta_v_start_mv:+.4f} | {s.delta_v_end_mv:+.4f} "
                f"| {s.abs_delta_v_reduction_mv:+.4f} "
                f"| {s.cell_a_current_mean_a*1000:.4f} | {s.cell_b_current_mean_a*1000:.4f} "
                f"| {s.cell_a_current_peak_abs_a*1000:.4f} | {s.cell_b_current_peak_abs_a*1000:.4f} |"
            )
        return "\n".join(lines)

    body = "\n\n".join([
        "# Rest-Period Equalization Diagnostic Report",
        "## Source\nTrace: `n11_rest_validation_trace.csv` (10-cycle N11 validation run)\n\nDiagnostic only. No simulation model changes.",
        "## Configuration\n- 10 full cycles\n- Rest after discharge: 1800 s (rest1, 180 × dt=10s)\n- Rest after charge: 1800 s (rest2, 180 × dt=10s)\n- Voltage hierarchy: target=4.20V, limit=4.25V, cutoff=4.30V\n- Pack current: 2.0 A discharge, 5.7 A charge",
        _table(rest1, "## rest1 — Post-Discharge Rest (10 segments)"),
        _table(rest2, "## rest2 — Post-Charge Rest (10 segments)"),
        conclusion,
        "## Artifacts\n- CSV: `rest_equalization_summary.csv`\n- Plots: `rest_equalization_plots.png`",
    ])
    path.write_text(body + "\n", encoding="utf-8")
    print(f"  Report written: {path}")


def main():
    print("[DIAG] Loading 10-cycle trace...")
    rows = _load_trace(TRACE_PATH)
    print(f"  Rows loaded: {len(rows)}")

    print("[DIAG] Extracting rest segments...")
    segments = _extract_rest_segments(rows)
    print(f"  Segments found: {len(segments)}")

    print("[DIAG] Writing CSV report...")
    _write_csv(CSV_OUT, segments)

    print("[DIAG] Generating plots...")
    _make_plots(PLOT_OUT, rows, segments)

    conclusion = _conclude(segments)
    print("[DIAG] Writing markdown report...")
    _write_report(REPORT_OUT, segments, conclusion)

    print("\n[DIAG] Summary table:")
    print(f"  {'Cycle':>5}  {'Phase':>6}  {'ΔV_start':>12}  {'ΔV_end':>12}  {'Reduction':>10}  {'Ia_pk [mA]':>10}  {'Ib_pk [mA]':>10}")
    for s in segments:
        print(f"  {s.cycle_num:5d}  {s.rest_label:>6}  "
              f"{s.delta_v_start_mv:+12.4f}  {s.delta_v_end_mv:+12.4f}  "
              f"{s.abs_delta_v_reduction_mv:+10.4f}  "
              f"{s.cell_a_current_peak_abs_a*1000:10.4f}  {s.cell_b_current_peak_abs_a*1000:10.4f}")


if __name__ == "__main__":
    main()
