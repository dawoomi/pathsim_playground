#!/usr/bin/env python3
"""Standalone Chen2020 DFN characterization using pure PyBaMM.

This script intentionally avoids project-specific logic:
- No ParallelPackBlock
- No current sharing
- No SOC remapping from simulator
- No custom CC/CV implementation
- No simulation_engine usage

Runs three pure-DFN cases with PyBaMM Experiment:
1) 1C discharge
2) 1C charge (from discharged state)
3) 1C-CCCV charge (from discharged state)

Exports:
- Voltage vs Time
- Voltage vs Capacity
- Voltage vs SOC
- Current vs Time
- Per-scenario CSV
- Text report with requested metrics
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pybamm


@dataclass
class Series:
    name: str
    time_s: np.ndarray
    voltage_v: np.ndarray
    current_a: np.ndarray
    discharge_ah: np.ndarray
    capacity_ah: np.ndarray
    soc_pct: np.ndarray


def solve_experiment(steps: Iterable[str], initial_soc: float | None = None):
    model = pybamm.lithium_ion.DFN()
    param = pybamm.ParameterValues("Chen2020")
    experiment = pybamm.Experiment(list(steps))
    sim = pybamm.Simulation(model, parameter_values=param, experiment=experiment)

    if initial_soc is None:
        return sim.solve()
    return sim.solve(initial_soc=float(initial_soc))


def extract_core(solution) -> Dict[str, np.ndarray]:
    # Use raw PyBaMM outputs only.
    t = np.asarray(solution.t, dtype=float)
    v = np.asarray(solution["Terminal voltage [V]"].entries, dtype=float)
    i = np.asarray(solution["Current [A]"].entries, dtype=float)
    qd = np.asarray(solution["Discharge capacity [A.h]"].entries, dtype=float)
    return {
        "time_s": t,
        "voltage_v": v,
        "current_a": i,
        "discharge_ah": qd,
    }


def segment_from_mask(name: str, data: Dict[str, np.ndarray], mask: np.ndarray) -> Series:
    if not np.any(mask):
        raise RuntimeError(f"No samples found for segment: {name}")

    t = data["time_s"][mask]
    v = data["voltage_v"][mask]
    i = data["current_a"][mask]
    qd = data["discharge_ah"][mask]

    # Normalize time to segment start.
    t_rel = t - t[0]

    # Throughput capacity is positive in both charge/discharge segments.
    if qd[-1] >= qd[0]:
        # Discharge: discharge capacity increases.
        cap = qd - qd[0]
        denom = max(qd[-1] - qd[0], 1e-12)
        soc = 100.0 * (1.0 - (qd - qd[0]) / denom)
    else:
        # Charge: discharge capacity decreases.
        cap = qd[0] - qd
        denom = max(qd[0] - qd[-1], 1e-12)
        soc = 100.0 * ((qd[0] - qd) / denom)

    soc = np.clip(soc, 0.0, 100.0)

    return Series(
        name=name,
        time_s=t_rel,
        voltage_v=v,
        current_a=i,
        discharge_ah=qd,
        capacity_ah=cap,
        soc_pct=soc,
    )


def interp_y_at_x(x: np.ndarray, y: np.ndarray, x_target: float) -> float:
    order = np.argsort(x)
    x_sorted = x[order]
    y_sorted = y[order]

    x_unique, idx = np.unique(x_sorted, return_index=True)
    y_unique = y_sorted[idx]

    if x_target < x_unique[0] or x_target > x_unique[-1]:
        return float("nan")
    return float(np.interp(x_target, x_unique, y_unique))


def capacity_between_voltages(series: Series, v_high: float, v_low: float) -> float:
    """Compute delivered capacity between two voltages on one curve.

    For edge cases where v_high is above the measured max (or v_low below min),
    clamp to curve endpoints to keep the metric well-defined.
    """
    v = series.voltage_v
    q = series.capacity_ah

    v_max = float(np.max(v))
    v_min = float(np.min(v))

    if v_high > v_max:
        q_high = float(q[0])
    elif v_high < v_min:
        q_high = float(q[-1])
    else:
        q_high = interp_y_at_x(v, q, v_high)

    if v_low > v_max:
        q_low = float(q[0])
    elif v_low < v_min:
        q_low = float(q[-1])
    else:
        q_low = interp_y_at_x(v, q, v_low)

    if np.isnan(q_high) or np.isnan(q_low):
        return float("nan")
    return float(q_low - q_high)


def export_csv(series: Series, out_path: Path) -> None:
    with out_path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "time_s",
            "voltage_v",
            "current_a",
            "discharge_ah",
            "capacity_ah",
            "soc_pct",
        ])
        for row in zip(
            series.time_s,
            series.voltage_v,
            series.current_a,
            series.discharge_ah,
            series.capacity_ah,
            series.soc_pct,
        ):
            w.writerow([f"{float(v):.10g}" for v in row])


def plot_xy(series_list: Iterable[Series], x_key: str, y_key: str, title: str, xlabel: str, ylabel: str, out_path: Path) -> None:
    plt.figure(figsize=(9, 5.5))
    for s in series_list:
        x = getattr(s, x_key)
        y = getattr(s, y_key)
        plt.plot(x, y, label=s.name, linewidth=2)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=160)
    plt.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Characterize raw Chen2020 DFN behavior with pure PyBaMM")
    parser.add_argument(
        "--outdir",
        type=str,
        default=None,
        help="Output directory (default: scripts/output/chen2020_characterization_<timestamp>)",
    )
    args = parser.parse_args()

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    default_out = Path("scripts") / "output" / f"chen2020_characterization_{ts}"
    outdir = Path(args.outdir) if args.outdir else default_out
    outdir.mkdir(parents=True, exist_ok=True)

    # ---------- 1) 1C discharge ----------
    # Start near 100% to avoid exact-boundary event issues.
    sol_dis = solve_experiment([
        "Discharge at 1C until 3.0 V",
    ], initial_soc=0.999)
    dis = segment_from_mask(
        "1C Discharge",
        extract_core(sol_dis),
        mask=np.ones_like(sol_dis.t, dtype=bool),
    )

    # ---------- 2) 1C charge ----------
    # Use pre-discharge in the same pure-DFN experiment to start charge from 3.0V state.
    sol_cc = solve_experiment([
        "Discharge at 1C until 3.0 V",
        "Rest for 10 minutes",
        "Charge at 1C until 4.2 V",
    ], initial_soc=0.999)
    data_cc = extract_core(sol_cc)
    mask_cc_charge = data_cc["current_a"] < -1e-9
    cc = segment_from_mask("1C Charge", data_cc, mask_cc_charge)

    # ---------- 3) CCCV charge ----------
    sol_cccv = solve_experiment([
        "Discharge at 1C until 3.0 V",
        "Rest for 10 minutes",
        "Charge at 1C until 4.2 V",
        "Hold at 4.2 V until C/20",
    ], initial_soc=0.999)
    data_cccv = extract_core(sol_cccv)
    mask_cccv_charge = data_cccv["current_a"] < -1e-9
    cccv = segment_from_mask("CCCV Charge", data_cccv, mask_cccv_charge)

    # Export per-scenario CSV
    export_csv(dis, outdir / "discharge_1c.csv")
    export_csv(cc, outdir / "charge_1c.csv")
    export_csv(cccv, outdir / "charge_cccv.csv")

    # Plots requested
    scenarios = [dis, cc, cccv]
    plot_xy(
        scenarios,
        x_key="time_s",
        y_key="voltage_v",
        title="Chen2020 DFN: Voltage vs Time",
        xlabel="Time [s]",
        ylabel="Voltage [V]",
        out_path=outdir / "voltage_vs_time.png",
    )
    plot_xy(
        scenarios,
        x_key="capacity_ah",
        y_key="voltage_v",
        title="Chen2020 DFN: Voltage vs Capacity",
        xlabel="Capacity Throughput [Ah]",
        ylabel="Voltage [V]",
        out_path=outdir / "voltage_vs_capacity.png",
    )
    plot_xy(
        scenarios,
        x_key="soc_pct",
        y_key="voltage_v",
        title="Chen2020 DFN: Voltage vs SOC",
        xlabel="SOC [%]",
        ylabel="Voltage [V]",
        out_path=outdir / "voltage_vs_soc.png",
    )
    plot_xy(
        scenarios,
        x_key="time_s",
        y_key="current_a",
        title="Chen2020 DFN: Current vs Time",
        xlabel="Time [s]",
        ylabel="Current [A]",
        out_path=outdir / "current_vs_time.png",
    )

    # SOC at voltage targets (use discharge and CCCV-charge to show hysteresis)
    v_targets = [3.0, 3.2, 3.4, 3.6, 3.8, 4.0, 4.1, 4.2]
    soc_at_v_dis = {v: interp_y_at_x(dis.voltage_v, dis.soc_pct, v) for v in v_targets}
    soc_at_v_cccv = {v: interp_y_at_x(cccv.voltage_v, cccv.soc_pct, v) for v in v_targets}

    # Usable voltage windows
    dis_vmin, dis_vmax = float(np.min(dis.voltage_v)), float(np.max(dis.voltage_v))
    cc_vmin, cc_vmax = float(np.min(cc.voltage_v)), float(np.max(cc.voltage_v))
    cccv_vmin, cccv_vmax = float(np.min(cccv.voltage_v)), float(np.max(cccv.voltage_v))

    # CCCV CC/CV split (from raw traces)
    i0 = abs(float(cccv.current_a[0]))
    cv_start_idx = None
    for k in range(len(cccv.time_s)):
        if cccv.voltage_v[k] >= 4.195 and abs(cccv.current_a[k]) < 0.98 * i0:
            cv_start_idx = k
            break
    if cv_start_idx is None:
        for k in range(len(cccv.time_s)):
            if cccv.voltage_v[k] >= 4.199:
                cv_start_idx = k
                break

    if cv_start_idx is None:
        cc_duration_s = float(cccv.time_s[-1] - cccv.time_s[0])
        cv_duration_s = 0.0
    else:
        cc_duration_s = float(cccv.time_s[cv_start_idx] - cccv.time_s[0])
        cv_duration_s = float(cccv.time_s[-1] - cccv.time_s[cv_start_idx])

    # Capacity delivered between 4.2V and 3.0V (from 1C discharge curve)
    cap_42_to_30 = capacity_between_voltages(dis, 4.2, 3.0)

    # Text report
    report_path = outdir / "report.txt"
    with report_path.open("w") as f:
        f.write("Chen2020 Raw DFN Characterization (Pure PyBaMM)\n")
        f.write("=" * 72 + "\n\n")

        f.write("Run configuration\n")
        f.write("-" * 72 + "\n")
        f.write("Model: DFN\n")
        f.write("Parameter set: Chen2020\n")
        f.write("Scenarios: 1C discharge, 1C charge, CCCV charge\n\n")

        f.write("Voltage windows observed\n")
        f.write("-" * 72 + "\n")
        f.write(f"1C Discharge: {dis_vmax:.4f} V -> {dis_vmin:.4f} V\n")
        f.write(f"1C Charge:    {cc_vmin:.4f} V -> {cc_vmax:.4f} V\n")
        f.write(f"CCCV Charge:  {cccv_vmin:.4f} V -> {cccv_vmax:.4f} V\n\n")

        f.write("CCCV timing\n")
        f.write("-" * 72 + "\n")
        f.write(f"CC duration: {cc_duration_s:.1f} s ({cc_duration_s/3600.0:.3f} h)\n")
        f.write(f"CV duration: {cv_duration_s:.1f} s ({cv_duration_s/3600.0:.3f} h)\n\n")

        f.write("Capacity between 4.2V and 3.0V (from 1C discharge)\n")
        f.write("-" * 72 + "\n")
        if np.isnan(cap_42_to_30):
            f.write("Could not compute capacity metric (unexpected interpolation failure).\n\n")
        else:
            f.write(f"Delivered capacity (4.2V -> 3.0V): {cap_42_to_30:.6f} Ah\n")
            f.write("(If 4.2V is above measured 1C discharge max, capacity at 4.2V is clamped to segment start.)\n\n")

        f.write("SOC at specified voltages\n")
        f.write("(Discharge SOC and CCCV-charge SOC shown separately)\n")
        f.write("-" * 72 + "\n")
        f.write("Voltage[V],SOC_discharge[%],SOC_cccv_charge[%]\n")
        for v in v_targets:
            sd = soc_at_v_dis[v]
            sc = soc_at_v_cccv[v]
            sd_txt = "nan" if np.isnan(sd) else f"{sd:.6f}"
            sc_txt = "nan" if np.isnan(sc) else f"{sc:.6f}"
            f.write(f"{v:.1f},{sd_txt},{sc_txt}\n")

    print("\nChen2020 characterization complete.")
    print(f"Output directory: {outdir}")
    print("Generated files:")
    for p in sorted(outdir.glob("*")):
        print(f"- {p}")


if __name__ == "__main__":
    main()
