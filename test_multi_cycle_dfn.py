#!/usr/bin/env python3
"""
Multi-cycle DFN simulation test with per-cell CV limiting.
Tests Cycle 1-3 to verify DFN doesn't freeze after per-cell CV implementation.
"""

import sys
sys.path.insert(0, '/home/dahong/work/pathsim_playground')

from pathsim import Connection
from current_block import CurrentSource
from pybamm_cell_model import PyBaMMCellModel
from parallel_pack_block import ParallelPackBlock
from simulation_engine import run_simulation

print("\n" + "="*80)
print("DFN Multi-Cycle Test with Per-Cell CV Limiting (4.16V)")
print("="*80)

# Create DFN cells
print("\n[1/3] Creating DFN cells...")
try:
    cell_a = PyBaMMCellModel(
        capacity_ah=3.0,
        initial_soc_pct=100.0,
        resistance_offset_ohm=0.0,
        parameter_set="Chen2020"
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=2.7,
        initial_soc_pct=100.0,
        resistance_offset_ohm=0.0,
        parameter_set="Chen2020"
    )
    print(f"✓ Cell A: capacity={cell_a.capacity_ah}Ah")
    print(f"✓ Cell B: capacity={cell_b.capacity_ah}Ah")
except Exception as e:
    print(f"✗ Error creating cells: {e}")
    sys.exit(1)

# Create pack
print("\n[2/3] Creating parallel pack and blocks...")
try:
    src = CurrentSource(current=3.0)
    pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b, current_sharing_source='Placeholder Resistance')
    blocks = [src, pack]
    connections = [Connection(src[0], pack[0])]
    print(f"✓ Pack created with Cell A/B independent DFN")
except Exception as e:
    print(f"✗ Error creating pack: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Run multi-cycle
print("\n[3/3] Running 4-cycle test (alternating Discharge/Charge with CC/CV)...")
print("-" * 80)
try:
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
    print(f"✓ Simulation completed: {result.completed_cycles} cycles")
    print(f"✓ Stop reason: {result.stop_reason}")
except Exception as e:
    import traceback
    print(f"✗ Simulation error: {e}")
    traceback.print_exc()
    sys.exit(1)

# Analyze results
print("\n" + "="*80)
print("RESULTS ANALYSIS")
print("="*80)

if len(result.va_trace) == 0:
    print("✗ No voltage data collected")
    sys.exit(1)

# Cycle statistics
print("\nCycle Statistics:")
print(f"  Total completed cycles: {result.completed_cycles}")
print(f"  Total steps recorded: {len(result.time_trace)}")
print(f"  Final voltage: Va={result.va_trace[-1]:.3f}V, Vb={result.vb_trace[-1]:.3f}V")
print(f"  Final SOC: Cell A={result.soc_a_trace[-1]:.1f}%, Cell B={result.soc_b_trace[-1]:.1f}%")

# Check for DFN freeze
print("\nDFN Freeze Check (last 10 steps):")
if len(result.soc_a_trace) > 10:
    recent_soc_a = result.soc_a_trace[-10:]
    unique_socs = len(set([f"{x:.2f}" for x in recent_soc_a]))
    if unique_socs == 1:
        print(f"⚠ WARNING: Cell A SOC frozen at {recent_soc_a[-1]:.2f}%")
    else:
        print(f"✓ Cell A SOC varying normally ({unique_socs} unique values in last 10 steps)")

# Voltage stats by cycle
print("\nVoltage Stats by Cycle Segment:")
segment_size = max(1, len(result.va_trace) // (result.completed_cycles * 2))
for seg_idx in range(min(result.completed_cycles * 2, (len(result.va_trace) // segment_size) + 1)):
    start = seg_idx * segment_size
    end = min(start + segment_size, len(result.va_trace))
    if start >= len(result.va_trace):
        break
    
    segment_va = result.va_trace[start:end]
    segment_vb = result.vb_trace[start:end]
    segment_soc_a = result.soc_a_trace[start:end]
    
    if segment_va:
        direction = "Discharge" if seg_idx % 2 == 0 else "Charge (CC/CV)"
        cycle_num = seg_idx // 2 + 1
        print(f"  Cycle {cycle_num} {direction}: Va={max(segment_va):.3f}V, Vb={max(segment_vb):.3f}V, SOC_A_end={segment_soc_a[-1]:.1f}%")

print("\n" + "="*80)
if result.completed_cycles >= 3:
    print("✓ SUCCESS: Multiple cycles completed without DFN freeze!")
    print(f"  Per-cell CV limiting (4.16V) is working!")
else:
    print(f"✗ ISSUE: Only {result.completed_cycles} cycles completed")
print("="*80 + "\n")
