"""Pack voltage debug plot: analyze post-charge plateau behavior.

Goal: Distinguish between:
  A. True voltage convergence (decreasing voltage gap)
  B. Cell voltage event saturation (Va/Vb near 4.20V, no further rise)
  C. State-update freeze (non-zero voltage gap, currents unchanged)
"""

from pathlib import Path
import csv

import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

# Read CSV
csv_path = ROOT / "cycle_feasibility_test_trace.csv"
data = {}
with csv_path.open() as f:
    reader = csv.DictReader(f)
    for row in reader:
        case = row["cycle_id"]
        if case not in data:
            data[case] = {
                "time": [], "va": [], "vb": [], "vbus": [],
                "vgap": [], "ia": [], "ib": []
            }
        data[case]["time"].append(float(row["time_s"]))
        data[case]["va"].append(float(row["va_v"]))
        data[case]["vb"].append(float(row["vb_v"]))
        data[case]["vbus"].append(float(row["vbus_v"]))
        data[case]["vgap"].append(float(row["voltage_gap_v"]))
        data[case]["ia"].append(float(row["ia_a"]))
        data[case]["ib"].append(float(row["ib_a"]))

# Filter to interesting cycles: charges (Cycle-2, Cycle-5)
cases_to_plot = ["Cycle-2", "Cycle-5"]

fig = plt.figure(figsize=(16, 10))
gs = gridspec.GridSpec(3, 2, figure=fig, hspace=0.4, wspace=0.3)

colors = {"Cycle-2": "red", "Cycle-5": "orange"}

# Figure 1: Va and Vb vs Time (both cycles)
ax1 = fig.add_subplot(gs[0, :])
for case in cases_to_plot:
    ax1.plot(data[case]["time"], data[case]["va"], "o-", label=f"{case} Va", 
             color=colors[case], linewidth=2, markersize=4)
    ax1.plot(data[case]["time"], data[case]["vb"], "s--", label=f"{case} Vb", 
             color=colors[case], linewidth=1.5, markersize=3, alpha=0.7)
ax1.axhline(4.15, color="gray", linestyle=":", linewidth=1, label="Target (4.15V)")
ax1.axhline(4.20, color="red", linestyle=":", linewidth=1, label="DFN Max (4.20V)")
ax1.set_xlabel("Time [s]")
ax1.set_ylabel("Cell Voltage [V]")
ax1.set_title("Figure 1: Cell Voltages Va & Vb vs Time")
ax1.legend(fontsize=8, loc="best", ncol=3)
ax1.grid(True, alpha=0.3)

# Figure 2: Voltage Gap vs Time
ax2 = fig.add_subplot(gs[1, 0])
for case in cases_to_plot:
    ax2.plot(data[case]["time"], data[case]["vgap"], "o-", label=case, 
             color=colors[case], linewidth=2, markersize=4)
ax2.axhline(0, color="k", linestyle=":", linewidth=0.5)
ax2.set_xlabel("Time [s]")
ax2.set_ylabel("Voltage Gap [V]")
ax2.set_title("Figure 2: Voltage Gap (Va - Vb)")
ax2.legend(fontsize=9)
ax2.grid(True, alpha=0.3)

# Figure 3: Vbus vs Time
ax3 = fig.add_subplot(gs[1, 1])
for case in cases_to_plot:
    ax3.plot(data[case]["time"], data[case]["vbus"], "o-", label=case, 
             color=colors[case], linewidth=2, markersize=4)
ax3.axhline(4.15, color="gray", linestyle=":", linewidth=1, alpha=0.5)
ax3.set_xlabel("Time [s]")
ax3.set_ylabel("Bus Voltage [V]")
ax3.set_title("Figure 3: Bus Voltage (Vbus = Va - Ia·Rc)")
ax3.legend(fontsize=9)
ax3.grid(True, alpha=0.3)

# Figure 4: Ia and Ib vs Time
ax4 = fig.add_subplot(gs[2, :])
for case in cases_to_plot:
    ax4.plot(data[case]["time"], data[case]["ia"], "o-", label=f"{case} Ia", 
             color=colors[case], linewidth=2, markersize=4)
    ax4.plot(data[case]["time"], data[case]["ib"], "s--", label=f"{case} Ib", 
             color=colors[case], linewidth=1.5, markersize=3, alpha=0.7)
ax4.axhline(0, color="k", linestyle=":", linewidth=0.5)
ax4.axhline(-2.0, color="gray", linestyle=":", linewidth=1, label="Target Ipack (-2.0A)")
ax4.set_xlabel("Time [s]")
ax4.set_ylabel("Current [A]")
ax4.set_title("Figure 4: Branch Currents Ia & Ib vs Time")
ax4.legend(fontsize=8, loc="best", ncol=2)
ax4.grid(True, alpha=0.3)

plt.suptitle(
    "Pack Voltage Debug: Post-Charge Plateau Analysis\n"
    "Charge cycles (Cycle-2, Cycle-5) at -2.0A pack current",
    fontsize=12, fontweight="bold"
)

fig.savefig(ROOT / "pack_voltage_debug_plots.png", dpi=100, bbox_inches="tight")
print(f"Saved: {ROOT / 'pack_voltage_debug_plots.png'}")

# Print analysis
print("\n=== Post-Charge Plateau Analysis ===\n")
for case in cases_to_plot:
    print(f"{case}:")
    print(f"  Steps: {len(data[case]['time'])}")
    if len(data[case]['time']) > 1:
        t_final = data[case]['time'][-1]
        va_final = data[case]['va'][-1]
        vb_final = data[case]['vb'][-1]
        vgap_final = data[case]['vgap'][-1]
        ia_final = data[case]['ia'][-1]
        ib_final = data[case]['ib'][-1]
        
        va_initial = data[case]['va'][0]
        vb_initial = data[case]['vb'][0]
        vgap_initial = data[case]['vgap'][0]
        ia_initial = data[case]['ia'][0]
        ib_initial = data[case]['ib'][0]
        
        print(f"  Duration: {t_final:.0f}s")
        print(f"  Final Va: {va_final:.4f}V (started {va_initial:.4f}V, delta {va_final-va_initial:+.4f}V)")
        print(f"  Final Vb: {vb_final:.4f}V (started {vb_initial:.4f}V, delta {vb_final-vb_initial:+.4f}V)")
        print(f"  Final Vgap: {vgap_final:.4f}V (started {vgap_initial:.4f}V, delta {vgap_final-vgap_initial:+.4f}V)")
        print(f"  Final Ia: {ia_final:.4f}A (started {ia_initial:.4f}A, delta {ia_final-ia_initial:+.4f}A)")
        print(f"  Final Ib: {ib_final:.4f}A (started {ib_initial:.4f}A, delta {ib_final-ib_initial:+.4f}A)")
        
        # Interpretation
        print(f"\n  Interpretation:")
        if abs(vgap_final) < 0.01:
            print(f"    → Voltage gap converged to near-zero (A: True convergence)")
        elif va_final >= 4.195 or vb_final >= 4.195:
            if abs(vgap_final) > 0.01:
                print(f"    → Cell(s) near 4.20V with non-zero gap (B: Event saturation)")
            else:
                print(f"    → Both cells near 4.20V, symmetric (B: Event saturation)")
        else:
            if abs(ia_final - ia_initial) < 0.001 and abs(vgap_final - vgap_initial) > 0.001:
                print(f"    → Non-zero gap, currents frozen (C: State-update freeze)")
            else:
                print(f"    → Mixed behavior, unclear")
        print()
