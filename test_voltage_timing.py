#!/usr/bin/env python3
"""
Detailed voltage and CC/CV timing analysis per cycle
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

print("\n" + "="*130)
print("Per-Cycle Voltage & CC/CV Timing Analysis")
print("="*130)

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

print("\n" + "="*130)
print("CYCLE-BY-CYCLE ANALYSIS")
print("="*130)

for cycle_num in range(1, result.completed_cycles + 1):
    indices = [i for i, c in enumerate(result.cycle_index_trace) if c == cycle_num]
    
    if not indices:
        continue
    
    idx_start = indices[0]
    idx_end = indices[-1]
    
    direction = "DISCHARGE" if cycle_num % 2 == 1 else "CHARGE"
    
    # Time info
    t_start = result.time_trace[idx_start]
    t_end = result.time_trace[idx_end]
    duration_s = t_end - t_start
    duration_h = duration_s / 3600.0
    
    # Voltage info
    va_start = result.va_trace[idx_start]
    va_end = result.va_trace[idx_end]
    va_min = min(result.va_trace[idx_start:idx_end+1])
    va_max = max(result.va_trace[idx_start:idx_end+1])
    
    vb_start = result.vb_trace[idx_start]
    vb_end = result.vb_trace[idx_end]
    vb_min = min(result.vb_trace[idx_start:idx_end+1])
    vb_max = max(result.vb_trace[idx_start:idx_end+1])
    
    # SOC info
    soc_a_start = result.soc_a_trace[idx_start]
    soc_a_end = result.soc_a_trace[idx_end]
    soc_b_start = result.soc_b_trace[idx_start]
    soc_b_end = result.soc_b_trace[idx_end]
    
    # Current info
    ia_start = result.ia_trace[idx_start]
    ia_end = result.ia_trace[idx_end]
    ib_start = result.ib_trace[idx_start]
    ib_end = result.ib_trace[idx_end]
    
    print(f"\n{'─'*130}")
    print(f"CYCLE {cycle_num}: {direction}")
    print(f"{'─'*130}")
    
    print(f"\n  TIMING:")
    print(f"    Start time:        {t_start:8.0f} s")
    print(f"    End time:          {t_end:8.0f} s")
    print(f"    Duration:          {duration_s:8.0f} s = {duration_h:6.2f} hours")
    
    print(f"\n  CELL A VOLTAGE:")
    print(f"    Start:             {va_start:8.3f} V")
    print(f"    End:               {va_end:8.3f} V")
    print(f"    Min:               {va_min:8.3f} V")
    print(f"    Max:               {va_max:8.3f} V")
    print(f"    Range:             {va_max - va_min:8.3f} V")
    
    print(f"\n  CELL B VOLTAGE:")
    print(f"    Start:             {vb_start:8.3f} V")
    print(f"    End:               {vb_end:8.3f} V")
    print(f"    Min:               {vb_min:8.3f} V")
    print(f"    Max:               {vb_max:8.3f} V")
    print(f"    Range:             {vb_max - vb_min:8.3f} V")
    
    print(f"\n  CELL A SOC & CURRENT:")
    print(f"    Start SOC:         {soc_a_start:8.2f}%")
    print(f"    End SOC:           {soc_a_end:8.2f}%")
    print(f"    Start current:     {ia_start:+8.3f} A")
    print(f"    End current:       {ia_end:+8.3f} A")
    
    print(f"\n  CELL B SOC & CURRENT:")
    print(f"    Start SOC:         {soc_b_start:8.2f}%")
    print(f"    End SOC:           {soc_b_end:8.2f}%")
    print(f"    Start current:     {ib_start:+8.3f} A")
    print(f"    End current:       {ib_end:+8.3f} A")
    
    # For charge cycles, find CC/CV transition
    if cycle_num % 2 == 0:  # Charge cycle
        cv_start_idx = None
        for j in range(idx_start, idx_end + 1):
            v_avg = (result.va_trace[j] + result.vb_trace[j]) / 2.0
            v_max = max(result.va_trace[j], result.vb_trace[j])
            if v_avg >= 4.05 or v_max >= 4.16:
                cv_start_idx = j
                break
        
        if cv_start_idx is not None:
            cc_duration = result.time_trace[cv_start_idx] - t_start
            cv_duration = t_end - result.time_trace[cv_start_idx]
            
            print(f"\n  CC/CV BREAKDOWN:")
            print(f"    CC phase duration: {cc_duration:8.0f} s = {cc_duration/3600.0:6.2f} hours")
            print(f"    CV phase duration: {cv_duration:8.0f} s = {cv_duration/3600.0:6.2f} hours")
            print(f"    CV start voltage:  {(result.va_trace[cv_start_idx] + result.vb_trace[cv_start_idx])/2.0:8.3f} V (avg)")
            print(f"    Expected: CC ~0.8h, CV ~1.0h for 1C charging")
            
            if cc_duration < 1800:  # Less than 30 minutes
                print(f"    ⚠ WARNING: CC phase very short (< 30min)")
            if cv_duration > 5400:  # More than 1.5 hours
                print(f"    ⚠ WARNING: CV phase very long (> 1.5h)")
        else:
            print(f"\n  CC/CV BREAKDOWN:")
            print(f"    No CV phase detected (pure CC charge)")

# Summary table
print(f"\n\n" + "="*130)
print("SUMMARY TABLE: Voltage Range Per Cycle")
print("="*130)

print(f"\n{'Cycle':<7} {'Cell':<7} {'Start V':<10} {'End V':<10} {'Min V':<10} {'Max V':<10} {'Range':<10} {'Duration':<15}")
print("─" * 130)

for cycle_num in range(1, result.completed_cycles + 1):
    indices = [i for i, c in enumerate(result.cycle_index_trace) if c == cycle_num]
    
    if not indices:
        continue
    
    idx_start = indices[0]
    idx_end = indices[-1]
    
    t_start = result.time_trace[idx_start]
    t_end = result.time_trace[idx_end]
    duration_h = (t_end - t_start) / 3600.0
    
    # Cell A
    va_start = result.va_trace[idx_start]
    va_end = result.va_trace[idx_end]
    va_min = min(result.va_trace[idx_start:idx_end+1])
    va_max = max(result.va_trace[idx_start:idx_end+1])
    
    print(f"{cycle_num:<7} {'A':<7} {va_start:<10.3f} {va_end:<10.3f} {va_min:<10.3f} {va_max:<10.3f} {va_max-va_min:<10.3f} {duration_h:>6.2f}h")
    
    # Cell B
    vb_start = result.vb_trace[idx_start]
    vb_end = result.vb_trace[idx_end]
    vb_min = min(result.vb_trace[idx_start:idx_end+1])
    vb_max = max(result.vb_trace[idx_start:idx_end+1])
    
    print(f"{' ':<7} {'B':<7} {vb_start:<10.3f} {vb_end:<10.3f} {vb_min:<10.3f} {vb_max:<10.3f} {vb_max-vb_min:<10.3f}")

print("\n" + "="*130)
print("PHYSICAL EXPECTATION FOR Li-ion 1C CC/CV:")
print("="*130)
print("  - Start voltage:     ~3.0V (after full discharge to 0%)")
print("  - CV transition:     ~4.05-4.10V (80-90% SOC)")
print("  - End voltage:       ~4.15-4.20V (95-100% SOC)")
print("  - Voltage range:     ~1.15-1.20V (4.2V - 3.0V)")
print("  - CC duration @ 1C:  ~0.7-0.9 hours")
print("  - CV duration @ 1C:  ~0.8-1.2 hours")
print("  - Total charge time: ~1.5-2.1 hours")
print("="*130 + "\n")
