"""N8.5: Generate equalization physics review plots from N7/N8 CSV data.
No new simulations. Reads existing output CSVs only.
"""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
N7_CSV = ROOT / "physical_equalization_validation.csv"
N8_CSV = ROOT / "contact_resistance_sensitivity_validation.csv"
OUT_PNG = ROOT / "equalization_physics_plots.png"

CASE_COLORS = {"A": "gray", "B": "royalblue", "C": "seagreen", "D": "crimson"}
CASE_LABELS = {
    "A": "Case A SOC=80/80%",
    "B": "Case B SOC=100/80%",
    "C": "Case C SOC=55/50%",
    "D": "Case D SOC=100/20%",
}
RC_COLORS = {"R0": "royalblue", "R1": "orangered", "R2": "seagreen",
             "R3": "mediumpurple", "R4": "darkorange"}


def main() -> None:
    n7 = pd.read_csv(N7_CSV)
    n8 = pd.read_csv(N8_CSV)

    fig = plt.figure(figsize=(16, 10))
    gs  = gridspec.GridSpec(2, 3, figure=fig, hspace=0.42, wspace=0.38)

    # ── Fig 1: Voltage Gap vs Time (N7 cases A/B/C/D) ────────────────────────
    ax1 = fig.add_subplot(gs[0, 0])
    for case_id in ["A", "B", "C", "D"]:
        sub = n7[n7.case_id == case_id]
        ax1.plot(sub.time_s / 60, sub.voltage_gap_v,
                 color=CASE_COLORS[case_id], label=CASE_LABELS[case_id], lw=1.8)
    ax1.axhline(0, color="black", lw=0.8, ls="--", alpha=0.4)
    ax1.set_xlabel("Time [min]")
    ax1.set_ylabel("Va − Vb [V]")
    ax1.set_title("Fig 1: Voltage Gap vs Time")
    ax1.legend(fontsize=7, loc="upper right")
    ax1.grid(True, alpha=0.3)

    # ── Fig 2: Equalization Current vs Time (N7 cases B/C/D) ─────────────────
    ax2 = fig.add_subplot(gs[0, 1])
    for case_id in ["B", "C", "D"]:
        sub = n7[n7.case_id == case_id]
        ax2.plot(sub.time_s / 60, sub.current_magnitude_a,
                 color=CASE_COLORS[case_id], label=CASE_LABELS[case_id], lw=1.8)
    ax2.set_xlabel("Time [min]")
    ax2.set_ylabel("|Ieq| [A]")
    ax2.set_title("Fig 2: Equalization Current vs Time")
    ax2.legend(fontsize=7, loc="upper right")
    ax2.grid(True, alpha=0.3)

    # ── Fig 3: |Ieq| vs Voltage Gap (N7 cases B/C/D) ─────────────────────────
    ax3 = fig.add_subplot(gs[0, 2])
    for case_id in ["B", "C", "D"]:
        sub = n7[n7.case_id == case_id].copy()
        sub = sub[sub.voltage_gap_v >= 0]   # keep positive side only
        ax3.scatter(sub.voltage_gap_v, sub.current_magnitude_a,
                    color=CASE_COLORS[case_id], label=CASE_LABELS[case_id],
                    s=12, alpha=0.7)
    # linear reference line using R0 Rc_total=0.2 ohm
    vg_ref = np.linspace(0, n7.voltage_gap_v.max() * 1.05, 100)
    ax3.plot(vg_ref, vg_ref / 0.20, "k--", lw=1.2, alpha=0.6,
             label="|ΔV|/Rc_total (R0, 0.2Ω)")
    ax3.set_xlabel("Voltage Gap Va − Vb [V]")
    ax3.set_ylabel("|Ieq| [A]")
    ax3.set_title("Fig 3: |Ieq| vs Voltage Gap")
    ax3.legend(fontsize=7)
    ax3.grid(True, alpha=0.3)

    # ── Fig 4: Rc_total sensitivity – initial |Ieq| vs Rc_total (N8 R0/R1/R2) ─
    ax4 = fig.add_subplot(gs[1, 0])
    rc_cases = ["R1", "R0", "R2"]
    rc_totals, init_ieqs = [], []
    for cid in rc_cases:
        first = n8[(n8.case_id == cid) & (n8.step_index == 0)].iloc[0]
        rc_totals.append(first.rc_total_ohm)
        init_ieqs.append(first.equalization_current_abs_a)

    ax4.scatter(rc_totals, init_ieqs, color=[RC_COLORS[c] for c in rc_cases],
                s=90, zorder=5)
    for cid, rc, ieq in zip(rc_cases, rc_totals, init_ieqs):
        ax4.annotate(f" {cid}", (rc, ieq), fontsize=8, va="center")

    # reference curve: ΔV / Rc_total using first-step voltage gap of R0
    vg0 = float(n8[(n8.case_id == "R0") & (n8.step_index == 0)].iloc[0].voltage_gap_v)
    rc_ref = np.linspace(min(rc_totals) * 0.7, max(rc_totals) * 1.2, 200)
    ax4.plot(rc_ref, vg0 / rc_ref, "k--", lw=1.2, alpha=0.6,
             label=f"|ΔV|/Rc (ΔV={vg0:.4f} V)")
    ax4.set_xlabel("Rc_total [Ω]")
    ax4.set_ylabel("Initial |Ieq| [A]")
    ax4.set_title("Fig 4: Rc Sensitivity (Initial |Ieq| vs Rc_total)")
    ax4.legend(fontsize=7)
    ax4.grid(True, alpha=0.3)
    ax4.set_xscale("log")
    ax4.set_yscale("log")

    # ── Fig 5: Vbus Position Shift (N8 R3 / R0 / R4 over time) ──────────────
    ax5 = fig.add_subplot(gs[1, 1])
    for cid, color, label in [
        ("R3", RC_COLORS["R3"], "R3 RcA=0.15>RcB=0.05"),
        ("R0", RC_COLORS["R0"], "R0 RcA=RcB=0.10"),
        ("R4", RC_COLORS["R4"], "R4 RcA=0.05<RcB=0.15"),
    ]:
        sub = n8[n8.case_id == cid]
        ax5.plot(sub.time_s / 60, sub.vbus_v,
                 color=color, label=label, lw=1.8)
    ax5.set_xlabel("Time [min]")
    ax5.set_ylabel("Vbus [V]")
    ax5.set_title("Fig 5: Vbus Position Shift (Asymmetric Rc)")
    ax5.legend(fontsize=7, loc="upper right")
    ax5.grid(True, alpha=0.3)

    # ── overall title ────────────────────────────────────────────────────────
    fig.suptitle(
        "N8.5 Equalization Physics Visualization Review\n"
        "Gates N7 (Cases A/B/C/D) and N8 (Cases R0/R1/R2/R3/R4) — existing data only",
        fontsize=11, y=1.01,
    )

    # hide the empty 6th slot
    fig.add_subplot(gs[1, 2]).set_visible(False)

    fig.savefig(OUT_PNG, dpi=150, bbox_inches="tight")
    print(f"saved_png={OUT_PNG}")


if __name__ == "__main__":
    main()
