"""Test script: 2-cycle validation with rest periods in Streamlit runtime configuration."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pathsim import Connection, Simulation
from pybamm_cell_model import PyBaMMCellModel
from parallel_pack_block import ParallelPackBlock
from current_block import CurrentSource
from simulation_engine import (
    SimulationConfig,
    apply_derived_upper_voltage_cutoff,
    derive_charge_voltage_limit,
    run_simulation,
)


def main():
    print("[TEST_REST] Starting 2-cycle validation with rest periods...")

    # Configuration: voltage hierarchy from previous validation
    charge_target_v = 4.20
    charge_limit_v = derive_charge_voltage_limit(charge_target_v)  # 4.25
    upper_cutoff_v = charge_target_v + 0.10  # 4.30

    print(f"[TEST_REST] Configuration:")
    print(f"  charge_target_v = {charge_target_v}")
    print(f"  charge_limit_v = {charge_limit_v}")
    print(f"  upper_cutoff_v = {upper_cutoff_v}")

    # Build cells with overrides
    overrides = apply_derived_upper_voltage_cutoff({}, charge_target_v)
    from simulation_engine import UPPER_VOLTAGE_CUTOFF_KEY

    cell_a = PyBaMMCellModel(
        capacity_ah=3.0,
        initial_soc_pct=99.9,
        parameter_set="Chen2020",
        parameter_overrides=overrides,
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=2.7,
        initial_soc_pct=99.9,
        parameter_set="Chen2020",
        parameter_overrides=overrides,
    )

    # Build pack
    pack = ParallelPackBlock(cell_a, cell_b, current_sharing_source="Placeholder Resistance")
    current_source = CurrentSource(0.0)
    connections = [Connection(current_source[0], pack[0])]
    blocks = [current_source, pack]

    # Create simulation config
    sim_config = SimulationConfig(
        charge_voltage_target_v=charge_target_v,
        charge_voltage_limit_v=charge_limit_v,
        cv_entry_v_per_cell=charge_target_v,
        safety_max_cell_v=charge_limit_v,
        discharge_voltage_cutoff_v=3.0,
        discharge_voltage_limit_v=3.0,
        cv_safety_timeout_s=43200.0,
    )

    # Run 2-cycle test with rest periods
    print("[TEST_REST] Running 2 cycles (Discharge+Rest, Charge+Rest)...")
    result = run_simulation(
        blocks=blocks,
        connections=connections,
        current_source=current_source,
        parallel_pack=pack,
        dt=1.0,
        simulation_mode="Full Cycle Mode",
        sim_duration=None,
        max_cycle_time=20000.0,
        pack_current=5.7,  # Discharge 1C
        cycle_count=1,  # 1 full cycle = Discharge + Charge
        alternate_charge_discharge=True,
        soc_lower_bound=0.0,
        soc_upper_bound=100.0,
        rest_duration_s=1800.0,
        sim_config=sim_config,
    )

    print(f"\n[TEST_REST] Results:")
    print(f"  Stop reason: {result.stop_reason}")
    print(f"  Cycles completed: {result.completed_cycles}")
    print(f"  Full cycles completed: {result.full_cycles_completed}")
    print(f"  Event count executed: {result.event_count_executed}")

    if len(result.cycle_reasons) > 0:
        print(f"\n[TEST_REST] Cycle reasons:")
        for reason in result.cycle_reasons:
            print(f"    {reason}")

    # Check for rest phase data (should have discharge + rest1 + charge + rest2)
    # Extract phases from trace
    print(f"\n[TEST_REST] Trace statistics:")
    print(f"  Total steps recorded: {len(result.time_trace)}")

    # Check if we have rest periods visible in the trace
    # Rest periods should show current near 0A
    rest_steps = [i for i, (ia, ib) in enumerate(zip(result.ia_trace, result.ib_trace)) if abs(ia) < 0.1 and abs(ib) < 0.1]
    print(f"  Steps with |Ia|<0.1A and |Ib|<0.1A (rest candidates): {len(rest_steps)}")

    # Check termination reasons
    charge_taper_count = sum(1 for r in result.cycle_reasons if "cv_taper_current" in r)
    wrapper_err_count = sum(1 for r in result.cycle_reasons if "wrapper_error" in r)
    max_voltage_count = sum(1 for r in result.cycle_reasons if "max_voltage_reached" in r)

    print(f"\n[TEST_REST] Termination analysis:")
    print(f"  cv_taper_current: {charge_taper_count}")
    print(f"  max_voltage_reached: {max_voltage_count}")
    print(f"  wrapper_errors: {wrapper_err_count}")

    # Extract final states
    if len(result.soc_a_trace) > 0:
        final_soc_a = result.soc_a_trace[-1]
        final_soc_b = result.soc_b_trace[-1]
        final_va = result.va_trace[-1]
        final_vb = result.vb_trace[-1]
        print(f"\n[TEST_REST] Final state:")
        print(f"  SOC_A: {final_soc_a:.2f}%")
        print(f"  SOC_B: {final_soc_b:.2f}%")
        print(f"  Va: {final_va:.4f}V")
        print(f"  Vb: {final_vb:.4f}V")

    # PASS criteria
    pass_criteria = {
        "All cycles complete": result.full_cycles_completed >= 1,
        "cv_taper_current termination": charge_taper_count >= 1,
        "No max_voltage_reached": max_voltage_count == 0,
        "No wrapper errors": wrapper_err_count == 0,
        "Rest periods present": len(rest_steps) > 100,  # At least 100 steps at low current
    }

    print(f"\n[TEST_REST] PASS Criteria:")
    for criterion, status in pass_criteria.items():
        print(f"  {'✓' if status else '✗'} {criterion}")

    all_pass = all(pass_criteria.values())
    print(f"\n[TEST_REST] Verdict: {'PASS' if all_pass else 'FAIL'}")

    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
