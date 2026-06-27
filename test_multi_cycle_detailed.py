#!/usr/bin/env python3
"""
Multi-cycle DFN test with detailed per-cycle CC/CV metrics.
"""

import sys
sys.path.insert(0, '/home/dahong/work/pathsim_playground')

from pathsim import Connection
from current_block import CurrentSource
from pybamm_cell_model import PyBaMMCellModel
from parallel_pack_block import ParallelPackBlock
from simulation_engine import run_simulation

print("\n" + "="*100)
print("DFN Multi-Cycle Test - Per-Cycle CC/CV Metrics")
print("="*100)

# Create DFN cells
cell_a = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=100.0, parameter_set="Chen2020")
cell_b = PyBaMMCellModel(capacity_ah=2.7, initial_soc_pct=100.0, parameter_set="Chen2020")

# Setup simulation
src = CurrentSource(current=3.0)
pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b, current_sharing_source='Placeholder Resistance')
blocks = [src, pack]
connections = [Connection(src[0], pack[0])]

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

print("\n" + "="*100)
print("PER-CYCLE METRICS")
print("="*100)

# Helper function to get discharge_capacity
def get_discharge_ah(cell):
    try:
        return float(cell._solution["Discharge capacity [A.h]"].entries[-1])
    except Exception:
        return float('nan')

# Identify charge cycles (odd cycles in alternating mode)
charge_cycle_indices = {}  # cycle_num -> list of trace indices

for i, cycle_num in enumerate(result.cycle_index_trace):
    # Charge cycles are cycles 2, 4, 6... (every other cycle in alternating discharge/charge)
    if cycle_num % 2 == 0:  # Cycle 2, 4, 6...
        if cycle_num not in charge_cycle_indices:
            charge_cycle_indices[cycle_num] = []
        charge_cycle_indices[cycle_num].append(i)

# Process each charge cycle
for cycle_num in sorted(charge_cycle_indices.keys()):
    indices = charge_cycle_indices[cycle_num]
    
    if not indices:
        continue
    
    i_start = indices[0]
    i_end = indices[-1]
    
    # Get timestamps
    t_start = result.time_trace[i_start]
    t_end = result.time_trace[i_end]
    cycle_duration = t_end - t_start
    
    # Track CV mode transitions
    cc_duration = 0.0
    cv_duration = 0.0
    cv_started_at_step = None
    
    for j in indices:
        # Voltage check: if V_avg >= 4.05V, we're in CV mode (from simulation_engine.py)
        v_avg = (result.va_trace[j] + result.vb_trace[j]) / 2.0
        v_max = max(result.va_trace[j], result.vb_trace[j])
        
        if v_avg >= 4.05 or v_max >= 4.16:  # CV detection condition
            if cv_started_at_step is None:
                cv_started_at_step = j
    
    # Calculate CC and CV durations
    if cv_started_at_step is None:
        # No CV detected
        cc_duration = cycle_duration
        cv_duration = 0.0
    else:
        # CC phase: from start to CV
        cc_duration = result.time_trace[cv_started_at_step] - t_start
        cv_duration = t_end - result.time_trace[cv_started_at_step]
    
    # Calculate charge accumulated
    # CC Ah = SOC change during CC phase
    # CV Ah = SOC change during CV phase
    
    i_cc_end = cv_started_at_step if cv_started_at_step is not None else i_end
    
    soc_a_cc_start = result.soc_a_trace[i_start]
    soc_a_cc_end = result.soc_a_trace[i_cc_end]
    soc_a_cv_end = result.soc_a_trace[i_end]
    
    cc_ah_a = (soc_a_cc_end - soc_a_cc_start) / 100.0 * cell_a.capacity_ah
    cv_ah_a = (soc_a_cv_end - soc_a_cc_end) / 100.0 * cell_a.capacity_ah
    
    soc_b_cc_start = result.soc_b_trace[i_start]
    soc_b_cc_end = result.soc_b_trace[i_cc_end]
    soc_b_cv_end = result.soc_b_trace[i_end]
    
    cc_ah_b = (soc_b_cc_end - soc_b_cc_start) / 100.0 * cell_b.capacity_ah
    cv_ah_b = (soc_b_cv_end - soc_b_cc_end) / 100.0 * cell_b.capacity_ah
    
    # Cycle end values
    soc_a_end = result.soc_a_trace[i_end]
    soc_b_end = result.soc_b_trace[i_end]
    va_end = result.va_trace[i_end]
    vb_end = result.vb_trace[i_end]
    
    # DFN discharge_capacity
    dah_a = get_discharge_ah(cell_a)
    dah_b = get_discharge_ah(cell_b)
    
    # Print per-cycle report
    discharge_cycle_num = cycle_num - 1
    print(f"\n{'─'*100}")
    print(f"CYCLE {discharge_cycle_num} → CYCLE {cycle_num} (Discharge → Charge with CC/CV)")
    print(f"{'─'*100}")
    
    print(f"\n  TIMING:")
    print(f"    CC duration:        {cc_duration:8.1f} sec")
    print(f"    CV duration:        {cv_duration:8.1f} sec")
    print(f"    Total cycle:        {cycle_duration:8.1f} sec")
    
    print(f"\n  CELL A CHARGE:")
    print(f"    CC charged:         {cc_ah_a:8.4f} Ah")
    print(f"    CV charged:         {cv_ah_a:8.4f} Ah")
    print(f"    Total charged:      {cc_ah_a + cv_ah_a:8.4f} Ah")
    print(f"    Cycle-end SOC:      {soc_a_end:8.1f}%")
    print(f"    Cycle-end voltage:  {va_end:8.4f} V")
    print(f"    DFN discharge_ah:   {dah_a:8.6f} Ah")
    
    print(f"\n  CELL B CHARGE:")
    print(f"    CC charged:         {cc_ah_b:8.4f} Ah")
    print(f"    CV charged:         {cv_ah_b:8.4f} Ah")
    print(f"    Total charged:      {cc_ah_b + cv_ah_b:8.4f} Ah")
    print(f"    Cycle-end SOC:      {soc_b_end:8.1f}%")
    print(f"    Cycle-end voltage:  {vb_end:8.4f} V")
    print(f"    DFN discharge_ah:   {dah_b:8.6f} Ah")
    
    print(f"\n  PACK TOTALS:")
    print(f"    CC charged:         {cc_ah_a + cc_ah_b:8.4f} Ah")
    print(f"    CV charged:         {cv_ah_a + cv_ah_b:8.4f} Ah")
    print(f"    Total charged:      {cc_ah_a + cv_ah_a + cc_ah_b + cv_ah_b:8.4f} Ah")

print("\n" + "="*100)
print("END OF REPORT")
print("="*100 + "\n")
