#!/usr/bin/env python3
"""
Charge cycle analysis: SOC-based Ah vs. Current-integrated Ah comparison.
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
print("Charge Cycle Analysis: SOC-based Ah vs. Current-integrated Ah")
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
print("CHARGE CYCLE REPORTS (Cycle 2 and Cycle 4)")
print("="*110)

# Identify charge cycles
charge_cycles = [2, 4]

for cycle_num in charge_cycles:
    indices = [i for i, c in enumerate(result.cycle_index_trace) if c == cycle_num]
    
    if not indices:
        continue
    
    idx_start = indices[0]
    idx_end = indices[-1]
    
    # ─────────────────────────────────────────────────────────────────
    # CELL A ANALYSIS
    # ─────────────────────────────────────────────────────────────────
    print(f"\n{'─'*110}")
    print(f"CYCLE {cycle_num} - CELL A CHARGE ANALYSIS")
    print(f"{'─'*110}")
    
    soc_a_start = result.soc_a_trace[idx_start]
    soc_a_end = result.soc_a_trace[idx_end]
    va_start = result.va_trace[idx_start]
    va_end = result.va_trace[idx_end]
    
    print(f"\n  1. CYCLE BOUNDARIES:")
    print(f"     Start SOC:         {soc_a_start:7.2f}%")
    print(f"     End SOC:           {soc_a_end:7.2f}%")
    print(f"     ─────────────────")
    print(f"     SOC increase:      {soc_a_end - soc_a_start:7.2f}%")
    
    print(f"\n  2. START/END VOLTAGE:")
    print(f"     Start voltage:     {va_start:7.3f} V")
    print(f"     End voltage:       {va_end:7.3f} V")
    
    # SOC-based Ah calculation
    soc_based_ah_a = (soc_a_end - soc_a_start) / 100.0 * cell_a.capacity_ah
    print(f"\n  3. SOC-BASED AH CALCULATION:")
    print(f"     ΔSOCₐ = {soc_a_end - soc_a_start:.2f}%")
    print(f"     Rated capacity = {cell_a.capacity_ah:.1f} Ah")
    print(f"     Calculated Ah = {soc_a_end - soc_a_start:.2f}% × {cell_a.capacity_ah:.1f} Ah")
    print(f"     ────────────────────────────────────────")
    print(f"     SOC-based Ah:      {soc_based_ah_a:7.4f} Ah")
    
    # Current-integrated Ah calculation
    dt = 30.0  # seconds per step
    current_based_ah_a = 0.0
    
    for j in range(idx_start, idx_end + 1):
        # ia is the current at step j (positive for charging)
        ia = result.ia_trace[j]
        current_based_ah_a += ia * dt / 3600.0  # Convert to Ah (A·s to A·h)
    
    print(f"\n  4. CURRENT-INTEGRATED AH CALCULATION:")
    print(f"     Integration: Σ(I_A × Δt) over {idx_end - idx_start + 1} steps")
    print(f"     Δt per step = {dt:.0f} seconds = {dt/3600.0:.6f} hours")
    print(f"     ─────────────────────────────────────")
    print(f"     Current-integrated Ah: {current_based_ah_a:7.4f} Ah")
    
    # Comparison
    print(f"\n  5. COMPARISON:")
    print(f"     SOC-based:         {soc_based_ah_a:7.4f} Ah")
    print(f"     Current-integrated: {current_based_ah_a:7.4f} Ah")
    print(f"     Difference:        {abs(soc_based_ah_a - current_based_ah_a):7.4f} Ah")
    print(f"     Error %:           {abs(soc_based_ah_a - current_based_ah_a) / max(soc_based_ah_a, 1e-6) * 100:.2f}%")
    
    # ─────────────────────────────────────────────────────────────────
    # CELL B ANALYSIS
    # ─────────────────────────────────────────────────────────────────
    print(f"\n{'─'*110}")
    print(f"CYCLE {cycle_num} - CELL B CHARGE ANALYSIS")
    print(f"{'─'*110}")
    
    soc_b_start = result.soc_b_trace[idx_start]
    soc_b_end = result.soc_b_trace[idx_end]
    vb_start = result.vb_trace[idx_start]
    vb_end = result.vb_trace[idx_end]
    
    print(f"\n  1. CYCLE BOUNDARIES:")
    print(f"     Start SOC:         {soc_b_start:7.2f}%")
    print(f"     End SOC:           {soc_b_end:7.2f}%")
    print(f"     ─────────────────")
    print(f"     SOC increase:      {soc_b_end - soc_b_start:7.2f}%")
    
    print(f"\n  2. START/END VOLTAGE:")
    print(f"     Start voltage:     {vb_start:7.3f} V")
    print(f"     End voltage:       {vb_end:7.3f} V")
    
    # SOC-based Ah calculation
    soc_based_ah_b = (soc_b_end - soc_b_start) / 100.0 * cell_b.capacity_ah
    print(f"\n  3. SOC-BASED AH CALCULATION:")
    print(f"     ΔSOCᵦ = {soc_b_end - soc_b_start:.2f}%")
    print(f"     Rated capacity = {cell_b.capacity_ah:.1f} Ah")
    print(f"     Calculated Ah = {soc_b_end - soc_b_start:.2f}% × {cell_b.capacity_ah:.1f} Ah")
    print(f"     ────────────────────────────────────────")
    print(f"     SOC-based Ah:      {soc_based_ah_b:7.4f} Ah")
    
    # Current-integrated Ah calculation
    current_based_ah_b = 0.0
    
    for j in range(idx_start, idx_end + 1):
        ib = result.ib_trace[j]
        current_based_ah_b += ib * dt / 3600.0
    
    print(f"\n  4. CURRENT-INTEGRATED AH CALCULATION:")
    print(f"     Integration: Σ(I_B × Δt) over {idx_end - idx_start + 1} steps")
    print(f"     Δt per step = {dt:.0f} seconds = {dt/3600.0:.6f} hours")
    print(f"     ─────────────────────────────────────")
    print(f"     Current-integrated Ah: {current_based_ah_b:7.4f} Ah")
    
    # Comparison
    print(f"\n  5. COMPARISON:")
    print(f"     SOC-based:         {soc_based_ah_b:7.4f} Ah")
    print(f"     Current-integrated: {current_based_ah_b:7.4f} Ah")
    print(f"     Difference:        {abs(soc_based_ah_b - current_based_ah_b):7.4f} Ah")
    print(f"     Error %:           {abs(soc_based_ah_b - current_based_ah_b) / max(soc_based_ah_b, 1e-6) * 100:.2f}%")
    
    # ─────────────────────────────────────────────────────────────────
    # PACK TOTALS
    # ─────────────────────────────────────────────────────────────────
    print(f"\n{'─'*110}")
    print(f"CYCLE {cycle_num} - PACK TOTALS")
    print(f"{'─'*110}")
    
    total_soc_based = soc_based_ah_a + soc_based_ah_b
    total_current_based = current_based_ah_a + current_based_ah_b
    
    print(f"\n  SOC-BASED TOTAL:         {total_soc_based:7.4f} Ah")
    print(f"  CURRENT-INTEGRATED TOTAL: {total_current_based:7.4f} Ah")
    print(f"  Difference:              {abs(total_soc_based - total_current_based):7.4f} Ah")
    print(f"  Error %:                 {abs(total_soc_based - total_current_based) / max(total_soc_based, 1e-6) * 100:.2f}%")
    
    # Why are they different?
    print(f"\n  INTERPRETATION:")
    if abs(soc_based_ah_a - current_based_ah_a) < 0.01 and abs(soc_based_ah_b - current_based_ah_b) < 0.01:
        print(f"    ✓ Both methods agree → Charge is accurately tracked")
    else:
        print(f"    ⚠ Difference suggests:")
        print(f"      - Coulomb counting (SOC) vs. current integration mismatch")
        print(f"      - Possible rounding errors in dt steps")
        print(f"      - Or internal DFN state divergence")

print("\n" + "="*110)
print("END OF ANALYSIS")
print("="*110 + "\n")
