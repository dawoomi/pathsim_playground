"""
Measure effective resistance vs SOC for Cell A and Cell B.

Produces:
  resistance_vs_soc.csv
  resistance_vs_soc.png
  resistance_change_analysis.json
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from datetime import datetime

import matplotlib.pyplot as plt

from pybamm_cell_model import PyBaMMCellModel
from simulation_engine import SimulationConfig


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
SOC_STEPS_PCT = list(range(1, 100))          # 1% to 99% (DFN avoids 0/100)
DISCHARGE_CURRENT_A = 2.85                   # ~0.5C for 5.7 Ah pack
CHARGE_CURRENT_A = -2.85                     # negative sign for charging
TEST_CURRENTS = {
    "discharge_0.5C": DISCHARGE_CURRENT_A,
    "charge_0.5C": CHARGE_CURRENT_A,
}
CAP_A = 3.0   # Ah
CAP_B = 2.7   # Ah
PARAMETER_SET = "Chen2020"

OUT_DIR = Path("scripts/output") / f"resistance_vs_soc_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
OUT_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Helper: advance a freshly initialised cell to target SOC then sample R
# ---------------------------------------------------------------------------
def sample_resistance_at_soc(capacity_ah: float, target_soc_pct: float, current_a: float) -> float:
    """Create a fresh cell at target_soc_pct and call get_effective_resistance."""
    cell = PyBaMMCellModel(
        capacity_ah=capacity_ah,
        initial_soc_pct=float(target_soc_pct),
        parameter_set=PARAMETER_SET,
    )
    if not cell._pybamm_enabled or cell._solution is None:
        return float("nan")
    r = cell.get_effective_resistance(current=current_a)
    return float(r)


# ---------------------------------------------------------------------------
# Main measurement loop
# ---------------------------------------------------------------------------
def main() -> None:
    print(f"[measure_resistance_vs_soc] Output directory: {OUT_DIR}")
    print(f"[measure_resistance_vs_soc] SOC sweep: {SOC_STEPS_PCT[0]}% .. {SOC_STEPS_PCT[-1]}% (1% steps)")

    rows: list[dict] = []

    total_steps = len(SOC_STEPS_PCT) * len(TEST_CURRENTS) * 2  # 2 cells
    done = 0
    t0 = time.perf_counter()

    for label, current in TEST_CURRENTS.items():
        print(f"\n[measure_resistance_vs_soc] current_mode={label}  ({current:+.2f} A)")
        for soc in SOC_STEPS_PCT:
            r_a = sample_resistance_at_soc(CAP_A, soc, current)
            r_b = sample_resistance_at_soc(CAP_B, soc, current)
            rows.append({
                "soc_pct": soc,
                "current_mode": label,
                "current_a": current,
                "r_a_ohm": r_a,
                "r_b_ohm": r_b,
            })
            done += 2
            elapsed = time.perf_counter() - t0
            eta = (elapsed / done) * (total_steps - done) if done else 0
            print(f"  SOC {soc:3d}%  R_A={r_a:.5f} Ohm  R_B={r_b:.5f} Ohm  "
                  f"[{done}/{total_steps}  elapsed={elapsed:.1f}s  ETA={eta:.0f}s]")

    total_elapsed = time.perf_counter() - t0
    print(f"\n[measure_resistance_vs_soc] Sweep complete in {total_elapsed:.1f}s")

    # -----------------------------------------------------------------------
    # Write CSV (manual, no pandas dependency required)
    # -----------------------------------------------------------------------
    csv_path = OUT_DIR / "resistance_vs_soc.csv"
    fieldnames = ["soc_pct", "current_mode", "current_a", "r_a_ohm", "r_b_ohm"]
    with csv_path.open("w") as fp:
        fp.write(",".join(fieldnames) + "\n")
        for r in rows:
            fp.write(",".join(str(r[k]) for k in fieldnames) + "\n")
    print(f"[measure_resistance_vs_soc] CSV written: {csv_path}")

    # -----------------------------------------------------------------------
    # Plot
    # -----------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(14, 5), sharey=False)
    styles = {"discharge_0.5C": ("tab:orange", "-"), "charge_0.5C": ("tab:blue", "--")}

    for label, current in TEST_CURRENTS.items():
        color, ls = styles[label]
        subset = [r for r in rows if r["current_mode"] == label]
        socs = [r["soc_pct"] for r in subset]
        ra = [r["r_a_ohm"] for r in subset]
        rb = [r["r_b_ohm"] for r in subset]
        axes[0].plot(socs, [v * 1000 for v in ra], color=color, ls=ls, marker=".", markersize=3, label=label)
        axes[1].plot(socs, [v * 1000 for v in rb], color=color, ls=ls, marker=".", markersize=3, label=label)

    for ax, title in zip(axes, ["Cell A (3.0 Ah)", "Cell B (2.7 Ah)"]):
        ax.set_title(f"Effective Resistance vs SOC — {title}")
        ax.set_xlabel("SOC [%]")
        ax.set_ylabel("Effective Resistance [mΩ]")
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)

    fig.tight_layout()
    png_path = OUT_DIR / "resistance_vs_soc.png"
    fig.savefig(png_path, dpi=150)
    plt.close(fig)
    print(f"[measure_resistance_vs_soc] PNG written: {png_path}")

    # -----------------------------------------------------------------------
    # Resistance change analysis
    # -----------------------------------------------------------------------
    def delta_stats(r_series: list[float], step: int) -> dict:
        """Compute max / avg |ΔR| over `step`-percent SOC windows."""
        deltas = []
        for i in range(step, len(r_series)):
            d = abs(r_series[i] - r_series[i - step])
            if d == d:  # skip nan
                deltas.append(d)
        if not deltas:
            return {"max_delta_ohm": None, "avg_delta_ohm": None,
                    "max_delta_mohm": None, "avg_delta_mohm": None}
        max_d = max(deltas)
        avg_d = sum(deltas) / len(deltas)
        return {
            "max_delta_ohm": round(max_d, 8),
            "avg_delta_ohm": round(avg_d, 8),
            "max_delta_mohm": round(max_d * 1000, 5),
            "avg_delta_mohm": round(avg_d * 1000, 5),
        }

    analysis = {}
    for label in TEST_CURRENTS:
        subset = [r for r in rows if r["current_mode"] == label]
        ra = [r["r_a_ohm"] for r in subset]
        rb = [r["r_b_ohm"] for r in subset]
        analysis[label] = {
            "cell_a": {},
            "cell_b": {},
        }
        for step_name, step in [("1pct", 1), ("2pct", 2), ("5pct", 5), ("10pct", 10)]:
            analysis[label]["cell_a"][f"delta_per_{step_name}_soc"] = delta_stats(ra, step)
            analysis[label]["cell_b"][f"delta_per_{step_name}_soc"] = delta_stats(rb, step)

    # Qualitative refresh-strategy impact
    def qualitative_impact(max_delta_mohm: float | None) -> str:
        if max_delta_mohm is None:
            return "unknown"
        if max_delta_mohm < 0.1:
            return "negligible — caching safe"
        if max_delta_mohm < 0.5:
            return "very small — caching likely safe"
        if max_delta_mohm < 2.0:
            return "small — minor current-sharing error expected"
        if max_delta_mohm < 5.0:
            return "moderate — noticeable current-sharing shift possible"
        return "large — per-timestep estimation may be warranted"

    refresh_strategies = ["every_timestep", "every_1pct_soc", "every_2pct_soc",
                          "every_5pct_soc", "every_10pct_soc"]
    step_map = {
        "every_timestep": None,
        "every_1pct_soc": "1pct",
        "every_2pct_soc": "2pct",
        "every_5pct_soc": "5pct",
        "every_10pct_soc": "10pct",
    }

    strategy_comparison: list[dict] = []
    for strategy in refresh_strategies:
        step_key = step_map[strategy]
        if step_key is None:
            strategy_comparison.append({
                "strategy": strategy,
                "max_delta_mohm_cell_a": "N/A (exact)",
                "max_delta_mohm_cell_b": "N/A (exact)",
                "qualitative_impact_cell_a": "exact — baseline",
                "qualitative_impact_cell_b": "exact — baseline",
                "relative_solve_calls_estimate": "1x (every step)",
            })
            continue

        # Use discharge as conservative worst-case
        d_a = analysis["discharge_0.5C"]["cell_a"][f"delta_per_{step_key}_soc"]
        d_b = analysis["discharge_0.5C"]["cell_b"][f"delta_per_{step_key}_soc"]
        step_int = int(step_key.replace("pct", ""))
        # Rough estimate: at ~1A/s SOC change rate, 1% step ≈ many seconds
        # Nominal SOC change rate for 5.7A / 5.7Ah ≈ 1%/360s at 1C
        step_estimate = f"~1/{step_int * 360}x relative" if step_int else "1x"

        strategy_comparison.append({
            "strategy": strategy,
            "max_delta_mohm_cell_a": d_a["max_delta_mohm"],
            "max_delta_mohm_cell_b": d_b["max_delta_mohm"],
            "qualitative_impact_cell_a": qualitative_impact(d_a["max_delta_mohm"]),
            "qualitative_impact_cell_b": qualitative_impact(d_b["max_delta_mohm"]),
            "relative_solve_calls_estimate": f"~1/{step_int} x per cycle",
        })

    output = {
        "sweep_config": {
            "soc_range": [SOC_STEPS_PCT[0], SOC_STEPS_PCT[-1]],
            "soc_step_pct": 1,
            "cell_a_capacity_ah": CAP_A,
            "cell_b_capacity_ah": CAP_B,
            "parameter_set": PARAMETER_SET,
            "test_currents": TEST_CURRENTS,
        },
        "delta_analysis": analysis,
        "strategy_comparison": strategy_comparison,
        "conclusion": (
            "See strategy_comparison for per-SOC-band accuracy impact. "
            "If max_delta_mohm across the sweep is < 1 mΩ for all relevant bands, "
            "SOC-band-based caching is a viable optimization."
        ),
    }

    json_path = OUT_DIR / "resistance_change_analysis.json"
    json_path.write_text(json.dumps(output, indent=2))
    print(f"[measure_resistance_vs_soc] Analysis JSON written: {json_path}")

    # -----------------------------------------------------------------------
    # Print short summary to stdout
    # -----------------------------------------------------------------------
    print("\n=== RESISTANCE CHANGE SUMMARY ===")
    for label in TEST_CURRENTS:
        print(f"\nCurrent mode: {label}")
        for cell_key in ("cell_a", "cell_b"):
            print(f"  {cell_key}:")
            for band in ("1pct", "2pct", "5pct", "10pct"):
                d = analysis[label][cell_key][f"delta_per_{band}_soc"]
                print(f"    per {band} SOC:  max_ΔR={d['max_delta_mohm']:.4f} mΩ  "
                      f"avg_ΔR={d['avg_delta_mohm']:.4f} mΩ")

    print("\n=== STRATEGY COMPARISON ===")
    for row in strategy_comparison:
        print(f"  {row['strategy']:<22s}  "
              f"Cell_A max_ΔR={row['max_delta_mohm_cell_a']}  "
              f"impact: {row['qualitative_impact_cell_a']}")


if __name__ == "__main__":
    main()
