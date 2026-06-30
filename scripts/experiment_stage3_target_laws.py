#!/usr/bin/env python3
"""Stage-3 target-law experiment (diagnostic only).

This script compares three proportional target-generation laws by temporarily
replacing simulation_engine._calculate_cv_charge_current during each run.
No architecture/state-machine/safety/pack-sharing/PyBaMM changes are made.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import simulation_engine as se
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from pathsim import Connection
from pybamm_cell_model import PyBaMMCellModel


def _target_linear(v_avg: float, i_cc: float) -> float:
    error = se.CHARGE_VOLTAGE_TARGET - v_avg
    margin = max(1e-12, se._CHARGE_CV_PER_CELL_MARGIN_V)
    ratio = error / margin
    if ratio <= 0.0:
        i = 0.0
    else:
        i = abs(i_cc) * min(1.0, ratio)
    return max(i, se._CHARGE_CV_MIN_CURRENT_A)


def _target_power(v_avg: float, i_cc: float, gamma: float = 1.5) -> float:
    error = se.CHARGE_VOLTAGE_TARGET - v_avg
    margin = max(1e-12, se._CHARGE_CV_PER_CELL_MARGIN_V)
    ratio = error / margin
    if ratio <= 0.0:
        shaped = 0.0
    else:
        shaped = min(1.0, ratio) ** gamma
    i = abs(i_cc) * shaped
    return max(i, se._CHARGE_CV_MIN_CURRENT_A)


def _target_quadratic(v_avg: float, i_cc: float) -> float:
    error = se.CHARGE_VOLTAGE_TARGET - v_avg
    margin = max(1e-12, se._CHARGE_CV_PER_CELL_MARGIN_V)
    ratio = error / margin
    if ratio <= 0.0:
        shaped = 0.0
    else:
        shaped = min(1.0, ratio) ** 2.0
    i = abs(i_cc) * shaped
    return max(i, se._CHARGE_CV_MIN_CURRENT_A)


def _osc_ratio(series: np.ndarray, threshold: float = 0.1) -> float:
    d = np.diff(series)
    up = int(np.sum(d > threshold))
    dn = int(np.sum(d < -threshold))
    if max(up, dn) == 0:
        return 0.0
    return min(up, dn) / max(up, dn)


def _run_one(name: str, target_fn, dt: float = 1.0) -> tuple[pd.DataFrame, dict]:
    original = se._calculate_cv_charge_current

    def patched(va: float, vb: float, cc_current: float, capacity_ah: float) -> float:
        v_avg = 0.5 * (va + vb)
        return target_fn(v_avg, cc_current)

    try:
        se._calculate_cv_charge_current = patched

        cell_a = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")
        cell_b = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")
        current_source = CurrentSource(current=10.0)
        pack = ParallelPackBlock(
            cell_a=cell_a,
            cell_b=cell_b,
            current_sharing_source="Placeholder Resistance",
        )

        result = se.run_simulation(
            blocks=[current_source, pack],
            connections=[Connection(current_source[0], pack[0])],
            current_source=current_source,
            parallel_pack=pack,
            dt=dt,
            simulation_mode="Full Cycle Mode",
            sim_duration=None,
            max_cycle_time=20000.0,
            pack_current=10.0,
            cycle_count=2,
            alternate_charge_discharge=True,
            soc_lower_bound=0.0,
            soc_upper_bound=100.0,
        )

        charge_idxs = [i for i, c in enumerate(result.cycle_index_trace) if int(c) == 2]
        if not charge_idxs:
            raise RuntimeError(f"{name}: charge cycle not reached")

        cv_start_idx = None
        for i in charge_idxs:
            va = float(result.va_trace[i])
            vb = float(result.vb_trace[i])
            if max(va, vb) >= se.CV_ENTRY_V_PER_CELL:
                cv_start_idx = i
                break
        if cv_start_idx is None:
            raise RuntimeError(f"{name}: CV phase not detected")

        cv_idxs = [i for i in charge_idxs if i >= cv_start_idx]

        t = np.array([float(result.time_trace[i]) for i in cv_idxs])
        va = np.array([float(result.va_trace[i]) for i in cv_idxs])
        vb = np.array([float(result.vb_trace[i]) for i in cv_idxs])
        v_avg = 0.5 * (va + vb)
        i_pack = np.array([float(result.ia_trace[i]) + float(result.ib_trace[i]) for i in cv_idxs])
        i_pack_abs = np.abs(i_pack)

        target_trace = np.array([target_fn(v, 10.0) for v in v_avg])

        df = pd.DataFrame(
            {
                "time_s": t,
                "v_avg": v_avg,
                "voltage_error": se.CHARGE_VOLTAGE_TARGET - v_avg,
                "target_current_a": target_trace,
                "measured_current_abs_a": i_pack_abs,
                "law": name,
            }
        )

        taper_thr = se.CV_TAPER_CURRENT_THRESHOLD_A_FRACTION * pack.cell_a.capacity_ah
        i_avg_abs = 0.5 * i_pack_abs
        taper_reached = bool(np.any((v_avg >= se.CHARGE_VOLTAGE_TARGET) & (i_avg_abs <= taper_thr)))
        termination_reason = result.cycle_reasons[1] if len(result.cycle_reasons) > 1 else "N/A"

        metrics = {
            "law": name,
            "oscillation_ratio": float(_osc_ratio(i_pack_abs, threshold=0.1)),
            "voltage_std_v": float(np.std(v_avg)),
            "taper_current_reached": taper_reached,
            "termination_reason": termination_reason,
            "target_current_min_a": float(np.min(target_trace)),
            "target_current_max_a": float(np.max(target_trace)),
            "measured_current_end_abs_a": float(i_pack_abs[-1]),
        }

        return df, metrics
    finally:
        se._calculate_cv_charge_current = original


def main() -> None:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts") / "output" / f"target_law_experiment_{ts}"
    out_dir.mkdir(parents=True, exist_ok=True)

    cases = [
        ("linear", _target_linear),
        ("power_1p5", _target_power),
        ("quadratic", _target_quadratic),
    ]

    all_df = []
    metrics = []

    for name, fn in cases:
        df, m = _run_one(name, fn, dt=1.0)
        all_df.append(df)
        metrics.append(m)

        df.to_csv(out_dir / f"cv_trace_{name}.csv", index=False)

        plt.figure(figsize=(10, 4))
        plt.plot(df["time_s"], df["target_current_a"], label="target_current")
        plt.plot(df["time_s"], df["measured_current_abs_a"], label="measured_current")
        plt.title(f"CV Current Trace - {name}")
        plt.xlabel("time [s]")
        plt.ylabel("current [A]")
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig(out_dir / f"current_trace_{name}.png", dpi=150)
        plt.close()

    summary_df = pd.DataFrame(metrics)
    summary_df.to_csv(out_dir / "comparison_summary.csv", index=False)

    with open(out_dir / "comparison_summary.json", "w") as f:
        json.dump(metrics, f, indent=2)

    combined = pd.concat(all_df, ignore_index=True)
    combined.to_csv(out_dir / "cv_trace_all_laws.csv", index=False)

    plt.figure(figsize=(11, 5))
    for name in ["linear", "power_1p5", "quadratic"]:
        d = combined[combined["law"] == name]
        plt.plot(d["time_s"], d["target_current_a"], label=f"target-{name}")
    plt.title("Target Current Comparison Across Laws")
    plt.xlabel("time [s]")
    plt.ylabel("target current [A]")
    plt.legend(ncol=3)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_dir / "target_trace_comparison.png", dpi=150)
    plt.close()

    plt.figure(figsize=(11, 5))
    for name in ["linear", "power_1p5", "quadratic"]:
        d = combined[combined["law"] == name]
        plt.plot(d["time_s"], d["measured_current_abs_a"], label=f"measured-{name}")
    plt.title("Measured Current Comparison Across Laws")
    plt.xlabel("time [s]")
    plt.ylabel("measured current |i_pack| [A]")
    plt.legend(ncol=3)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_dir / "measured_trace_comparison.png", dpi=150)
    plt.close()

    print(f"RESULT_DIR={out_dir}")
    print(summary_df.to_string(index=False))


if __name__ == "__main__":
    main()
