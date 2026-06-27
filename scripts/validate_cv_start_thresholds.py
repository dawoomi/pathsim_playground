#!/usr/bin/env python3
"""Standalone validation: impact of CC->CV entry threshold.

This script does NOT modify production files on disk.
It monkeypatches simulation constants in memory only for each run.

Compared cases:
1) Existing logic: CV starts at current production value
2) CV starts at 4.19 V
3) CV starts only at charge voltage target (V_target)

Reported metrics (for first charge cycle, cycle #2):
- CC duration
- CV duration
- Charge Ah throughput
- Final SOC
- Maximum cell voltage
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import simulation_engine as se
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from pathsim import Connection
from pybamm_cell_model import PyBaMMCellModel


@dataclass
class CaseResult:
    label: str
    cv_start_v: float
    cc_duration_s: float
    cv_duration_s: float
    charge_ah: float
    final_soc_a: float
    final_soc_b: float
    final_soc_avg: float
    max_cell_voltage_v: float
    cycle_reason: str


def _run_one_case(label: str, cv_start_v: float) -> CaseResult:
    # Save/restore production constants in-memory only.
    original_cv_start = se._CHARGE_VOLTAGE_CV_START_V

    try:
        se._CHARGE_VOLTAGE_CV_START_V = float(cv_start_v)

        # Symmetric configuration for apples-to-apples comparison.
        cell_a = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")
        cell_b = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")
        pack_current = 10.0  # 1C for 10Ah pack

        current_source = CurrentSource(current=pack_current)
        pack = ParallelPackBlock(
            cell_a=cell_a,
            cell_b=cell_b,
            current_sharing_source="Placeholder Resistance",
        )
        connections = [Connection(current_source[0], pack[0])]
        blocks = [current_source, pack]

        # 2 cycles = discharge then charge (focus on first charge behavior)
        result = se.run_simulation(
            blocks=blocks,
            connections=connections,
            current_source=current_source,
            parallel_pack=pack,
            dt=1.0,
            simulation_mode="Full Cycle Mode",
            sim_duration=None,
            max_cycle_time=20000.0,
            pack_current=pack_current,
            cycle_count=2,
            alternate_charge_discharge=True,
            soc_lower_bound=0.0,
            soc_upper_bound=100.0,
        )

        charge_idxs = [i for i, c in enumerate(result.cycle_index_trace) if int(c) == 2]
        if not charge_idxs:
            raise RuntimeError("Charge cycle (#2) not reached")

        i_start = charge_idxs[0]
        i_end = charge_idxs[-1]

        # Determine CV entry by exact production condition.
        cv_entry = None
        for i in charge_idxs:
            va = float(result.va_trace[i])
            vb = float(result.vb_trace[i])
            v_avg = 0.5 * (va + vb)
            v_max = max(va, vb)
            if v_avg >= se._CHARGE_VOLTAGE_CV_START_V or v_max >= se._CHARGE_VOLTAGE_PER_CELL_LIMIT_V:
                cv_entry = i
                break

        # Durations
        cc_duration_s = 0.0
        cv_duration_s = 0.0
        if cv_entry is None:
            cc_duration_s = float(result.time_trace[i_end] - result.time_trace[i_start])
            cv_duration_s = 0.0
        else:
            cc_duration_s = float(result.time_trace[cv_entry] - result.time_trace[i_start])
            cv_duration_s = float(result.time_trace[i_end] - result.time_trace[cv_entry])

        # Charge Ah throughput during cycle 2 (integrate absolute pack current).
        charge_ah = 0.0
        for i in charge_idxs:
            ipack = float(result.ia_trace[i] + result.ib_trace[i])
            charge_ah += abs(ipack) / 3600.0  # dt=1s

        final_soc_a = float(result.soc_a_trace[i_end])
        final_soc_b = float(result.soc_b_trace[i_end])
        final_soc_avg = 0.5 * (final_soc_a + final_soc_b)

        max_cell_voltage_v = max(
            max(float(result.va_trace[i]) for i in charge_idxs),
            max(float(result.vb_trace[i]) for i in charge_idxs),
        )

        cycle_reason = result.cycle_reasons[1] if len(result.cycle_reasons) > 1 else "N/A"

        return CaseResult(
            label=label,
            cv_start_v=float(cv_start_v),
            cc_duration_s=cc_duration_s,
            cv_duration_s=cv_duration_s,
            charge_ah=charge_ah,
            final_soc_a=final_soc_a,
            final_soc_b=final_soc_b,
            final_soc_avg=final_soc_avg,
            max_cell_voltage_v=max_cell_voltage_v,
            cycle_reason=cycle_reason,
        )

    finally:
        se._CHARGE_VOLTAGE_CV_START_V = original_cv_start


def _print_results(results: List[CaseResult]) -> None:
    print("\n=== CV START THRESHOLD COMPARISON (Standalone Validation) ===")
    print("Config: Chen2020, 5Ah/5Ah, Initial SOC 100%, 1C, Full Cycle Continuous (2 cycles)")
    print()

    header = (
        f"{'Case':<34} "
        f"{'CV_start[V]':>10} "
        f"{'CC_dur[s]':>10} "
        f"{'CV_dur[s]':>10} "
        f"{'Charge_Ah':>10} "
        f"{'Final_SOC[%]':>12} "
        f"{'Vmax[V]':>10}"
    )
    print(header)
    print("-" * len(header))

    for r in results:
        print(
            f"{r.label:<34} "
            f"{r.cv_start_v:>10.3f} "
            f"{r.cc_duration_s:>10.1f} "
            f"{r.cv_duration_s:>10.1f} "
            f"{r.charge_ah:>10.4f} "
            f"{r.final_soc_avg:>12.4f} "
            f"{r.max_cell_voltage_v:>10.4f}"
        )

    print("\nTermination reasons:")
    for r in results:
        print(f"- {r.label}: {r.cycle_reason}")


if __name__ == "__main__":
    cases = [
        ("Existing logic (current CV start)", float(se._CHARGE_VOLTAGE_CV_START_V)),
        ("CV starts at 4.19V", 4.19),
        ("CV starts at V_target", float(se._CHARGE_VOLTAGE_MAX_V)),
    ]

    out: List[CaseResult] = []
    for label, cv_start_v in cases:
        out.append(_run_one_case(label, cv_start_v))

    _print_results(out)
