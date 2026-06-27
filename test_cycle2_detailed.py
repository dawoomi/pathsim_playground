#!/usr/bin/env python3
"""
Charge cycle analysis: SOC-based Ah vs. Current-integrated Ah (with absolute current)
"""

import sys
sys.path.insert(0, '/home/dahong/work/pathsim_playground')

from pathsim import Connection
from current_block import CurrentSource
from pybamm_cell_model import PyBaMMCellModel
from parallel_pack_block import ParallelPackBlock
from simulation_engine import run_simulation

# Create DFN cells
cell_a = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=100.0, parameter_set="Chen2020")
cell_b = PyBaMMCellModel(capacity_ah=2.7, initial_soc_pct=100.0, parameter_set="Chen2020")

# Setup simulation
src = CurrentSource(current=3.0)
pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b, current_sharing_source='Placeholder Resistance')
blocks = [src, pack]
connections = [Connection(src[0], pack[0])]

print("\n" + "="*110)
print("Charge Cycle Analysis: SOC-based Ah vs. Current-integrated Ah (Absolute)")
print("="*110)

print("\nRunning 4-cycle simulation...")
result = run_simulation(
    blocks=blocks,
    connections=connections,
    current_source=src,
    parallel_pack=pack,
    dt=30.0,
    simulation_mode="Full Cycle Mode",
    sim_duration=None,
    max_cycle_time=20000.0,
    pack_current=3.0,
    cycle_count=4,
    alternate_charge_discharge=True,
    soc_lower_bound=0.0,
    soc_upper_bound=100.0,
)

print("\n" + "="*110)
print("CYCLE 2 - COMPLETE CHARGE CYCLE ANALYSIS")
print("="*110)

# Get Cycle 2 (charge cycle)
cycle_num = 2
indices = [i for i, c in enumerate(result.cycle_index_trace) if c == cycle_num]

if indices:
    idx_start = indices[0]
    idx_end = indices[-1]
    dt = 30.0
    
    print("\n╔════════════════════════════════════════════════════════════════════════════════════════════════════════════╗")
    print("║                                        CELL A CHARGE ANALYSIS                                              ║")
    print("╚════════════════════════════════════════════════════════════════════════════════════════════════════════════╝")
    
    soc_a_start = result.soc_a_trace[idx_start]
    soc_a_end = result.soc_a_trace[idx_end]
    va_start = result.va_trace[idx_start]
    va_end = result.va_trace[idx_end]
    
    print(f"\n  ┌─ CYCLE BOUNDARIES")
    print(f"  │")
    print(f"  │  Start SOC:              {soc_a_start:7.2f}%")
    print(f"  │  End SOC:                {soc_a_end:7.2f}%")
    print(f"  │  ─────────────────────────────")
    print(f"  │  SOC Increase:           {soc_a_end - soc_a_start:7.2f}%")
    print(f"  │")
    print(f"  │  Start Voltage:          {va_start:7.3f} V")
    print(f"  │  End Voltage:            {va_end:7.3f} V")
    
    # Method 1: SOC-based
    soc_increase_pct = soc_a_end - soc_a_start
    soc_based_ah = soc_increase_pct / 100.0 * cell_a.capacity_ah
    
    print(f"  └")
    print(f"\n  ┌─ METHOD 1: SOC-BASED CALCULATION")
    print(f"  │")
    print(f"  │  Formula: ΔSOCₐ (%) × Rated Capacity")
    print(f"  │")
    print(f"  │  ΔSOCₐ =              {soc_increase_pct:7.2f}%")
    print(f"  │  Rated Capacity =     {cell_a.capacity_ah:7.1f} Ah")
    print(f"  │  ─────────────────────────────")
    print(f"  │  {soc_increase_pct:.2f}% × {cell_a.capacity_ah:.1f} Ah = {soc_based_ah:7.4f} Ah")
    print(f"  │")
    print(f"  │  ✓ SOC-BASED RESULT:   {soc_based_ah:7.4f} Ah")
    print(f"  └")
    
    # Method 2: Current-integrated (absolute)
    current_based_ah = 0.0
    current_max = 0.0
    current_min = 0.0
    
    for j in range(idx_start, idx_end + 1):
        # Use absolute value of current (regardless of sign convention)
        ia = abs(result.ia_trace[j])
        current_based_ah += ia * dt / 3600.0
        current_max = max(current_max, ia)
        current_min = min(current_min, ia)
    
    print(f"\n  ┌─ METHOD 2: CURRENT-INTEGRATED CALCULATION")
    print(f"  │")
    print(f"  │  Formula: Σ(|I| × Δt) for all steps")
    print(f"  │")
    print(f"  │  Number of steps:     {idx_end - idx_start + 1}")
    print(f"  │  Time step (Δt):      {dt:.0f} seconds = {dt/3600.0:.6f} hours")
    print(f"  │  Current range:       {current_min:.4f} A to {current_max:.4f} A")
    print(f"  │  ─────────────────────────────")
    print(f"  │  ✓ CURRENT-INTEGRATED: {current_based_ah:7.4f} Ah")
    print(f"  └")
    
    # Comparison
    difference = abs(soc_based_ah - current_based_ah)
    error_pct = difference / max(soc_based_ah, 1e-6) * 100.0
    
    print(f"\n  ┌─ COMPARISON & VERIFICATION")
    print(f"  │")
    print(f"  │  SOC-based method:        {soc_based_ah:7.4f} Ah")
    print(f"  │  Current-integrated:      {current_based_ah:7.4f} Ah")
    print(f"  │  ─────────────────────────────")
    print(f"  │  Absolute difference:     {difference:7.4f} Ah")
    print(f"  │  Relative error:          {error_pct:7.2f}%")
    
    if error_pct < 1.0:
        print(f"  │  ✓ EXCELLENT AGREEMENT - Both methods consistent!")
    elif error_pct < 5.0:
        print(f"  │  ✓ GOOD AGREEMENT - Minor rounding differences")
    else:
        print(f"  │  ⚠ SIGNIFICANT DIFFERENCE - Investigate source")
    print(f"  └")
    
    # ─────────────────────────────────────────────────────────────────
    print(f"\n╔════════════════════════════════════════════════════════════════════════════════════════════════════════════╗")
    print("║                                        CELL B CHARGE ANALYSIS                                              ║")
    print("╚════════════════════════════════════════════════════════════════════════════════════════════════════════════╝")
    
    soc_b_start = result.soc_b_trace[idx_start]
    soc_b_end = result.soc_b_trace[idx_end]
    vb_start = result.vb_trace[idx_start]
    vb_end = result.vb_trace[idx_end]
    
    print(f"\n  ┌─ CYCLE BOUNDARIES")
    print(f"  │")
    print(f"  │  Start SOC:              {soc_b_start:7.2f}%")
    print(f"  │  End SOC:                {soc_b_end:7.2f}%")
    print(f"  │  ─────────────────────────────")
    print(f"  │  SOC Increase:           {soc_b_end - soc_b_start:7.2f}%")
    print(f"  │")
    print(f"  │  Start Voltage:          {vb_start:7.3f} V")
    print(f"  │  End Voltage:            {vb_end:7.3f} V")
    
    # Method 1: SOC-based
    soc_increase_pct_b = soc_b_end - soc_b_start
    soc_based_ah_b = soc_increase_pct_b / 100.0 * cell_b.capacity_ah
    
    print(f"  └")
    print(f"\n  ┌─ METHOD 1: SOC-BASED CALCULATION")
    print(f"  │")
    print(f"  │  Formula: ΔSOCᵦ (%) × Rated Capacity")
    print(f"  │")
    print(f"  │  ΔSOCᵦ =              {soc_increase_pct_b:7.2f}%")
    print(f"  │  Rated Capacity =     {cell_b.capacity_ah:7.1f} Ah")
    print(f"  │  ─────────────────────────────")
    print(f"  │  {soc_increase_pct_b:.2f}% × {cell_b.capacity_ah:.1f} Ah = {soc_based_ah_b:7.4f} Ah")
    print(f"  │")
    print(f"  │  ✓ SOC-BASED RESULT:   {soc_based_ah_b:7.4f} Ah")
    print(f"  └")
    
    # Method 2: Current-integrated (absolute)
    current_based_ah_b = 0.0
    current_max_b = 0.0
    current_min_b = 0.0
    
    for j in range(idx_start, idx_end + 1):
        ib = abs(result.ib_trace[j])
        current_based_ah_b += ib * dt / 3600.0
        current_max_b = max(current_max_b, ib)
        current_min_b = min(current_min_b, ib)
    
    print(f"\n  ┌─ METHOD 2: CURRENT-INTEGRATED CALCULATION")
    print(f"  │")
    print(f"  │  Formula: Σ(|I| × Δt) for all steps")
    print(f"  │")
    print(f"  │  Number of steps:     {idx_end - idx_start + 1}")
    print(f"  │  Time step (Δt):      {dt:.0f} seconds = {dt/3600.0:.6f} hours")
    print(f"  │  Current range:       {current_min_b:.4f} A to {current_max_b:.4f} A")
    print(f"  │  ─────────────────────────────")
    print(f"  │  ✓ CURRENT-INTEGRATED: {current_based_ah_b:7.4f} Ah")
    print(f"  └")
    
    # Comparison
    difference_b = abs(soc_based_ah_b - current_based_ah_b)
    error_pct_b = difference_b / max(soc_based_ah_b, 1e-6) * 100.0
    
    print(f"\n  ┌─ COMPARISON & VERIFICATION")
    print(f"  │")
    print(f"  │  SOC-based method:        {soc_based_ah_b:7.4f} Ah")
    print(f"  │  Current-integrated:      {current_based_ah_b:7.4f} Ah")
    print(f"  │  ─────────────────────────────")
    print(f"  │  Absolute difference:     {difference_b:7.4f} Ah")
    print(f"  │  Relative error:          {error_pct_b:7.2f}%")
    
    if error_pct_b < 1.0:
        print(f"  │  ✓ EXCELLENT AGREEMENT - Both methods consistent!")
    elif error_pct_b < 5.0:
        print(f"  │  ✓ GOOD AGREEMENT - Minor rounding differences")
    else:
        print(f"  │  ⚠ SIGNIFICANT DIFFERENCE - Investigate source")
    print(f"  └")
    
    # ─────────────────────────────────────────────────────────────────
    print(f"\n╔════════════════════════════════════════════════════════════════════════════════════════════════════════════╗")
    print("║                                           PACK TOTALS                                                      ║")
    print("╚════════════════════════════════════════════════════════════════════════════════════════════════════════════╝")
    
    total_soc = soc_based_ah + soc_based_ah_b
    total_current = current_based_ah + current_based_ah_b
    total_diff = abs(total_soc - total_current)
    total_error_pct = total_diff / max(total_soc, 1e-6) * 100.0
    
    print(f"\n  SOC-based total:          {total_soc:7.4f} Ah")
    print(f"  Current-integrated total: {total_current:7.4f} Ah")
    print(f"  ─────────────────────────────────────")
    print(f"  Pack difference:          {total_diff:7.4f} Ah")
    print(f"  Pack error %:             {total_error_pct:7.2f}%")
    
    if total_error_pct < 1.0:
        print(f"\n  ✓ PACK CHARGE TRACKING IS EXCELLENT!")
    elif total_error_pct < 5.0:
        print(f"\n  ✓ PACK CHARGE TRACKING IS GOOD")
    else:
        print(f"\n  ⚠ Pack tracking needs investigation")

print("\n" + "="*110)
print("END OF ANALYSIS")
print("="*110 + "\n")
