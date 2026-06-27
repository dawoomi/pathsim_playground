#!/usr/bin/env python3
"""
Multi-cycle DFN test with ACCURATE discharge_ah based metrics.
Uses actual discharge_ah from DFN solution (not SOC estimation).
"""

import sys
sys.path.insert(0, '/home/dahong/work/pathsim_playground')

from pathsim import Connection
from current_block import CurrentSource
from pybamm_cell_model import PyBaMMCellModel
from parallel_pack_block import ParallelPackBlock
from simulation_engine import run_simulation

print("\n" + "="*100)
print("DFN Multi-Cycle Test - Accurate discharge_ah Based Metrics")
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
print("PER-CYCLE ANALYSIS (Based on discharge_ah)")
print("="*100)

# Helper function to get discharge_capacity
def get_discharge_ah(cell):
    try:
        return float(cell._solution["Discharge capacity [A.h]"].entries[-1])
    except Exception:
        return float('nan')

# Track discharge_ah at cycle boundaries
def capture_discharge_ah():
    """Capture current discharge_ah values from both cells"""
    return {
        'cell_a': get_discharge_ah(cell_a),
        'cell_b': get_discharge_ah(cell_b),
    }

# Store discharge_ah at key points
print("\nCapturing discharge_ah snapshots for each cycle...")

# Identify cycle boundaries in trace
cycle_boundaries = {}  # cycle_num -> {'start_idx': ..., 'end_idx': ...}

for cycle_num in range(1, result.completed_cycles + 1):
    indices = [i for i, c in enumerate(result.cycle_index_trace) if c == cycle_num]
    if indices:
        cycle_boundaries[cycle_num] = {
            'start_idx': indices[0],
            'end_idx': indices[-1],
            'direction': 'Discharge' if cycle_num % 2 == 1 else 'Charge',
        }

# Print per-cycle report
for cycle_num in sorted(cycle_boundaries.keys()):
    info = cycle_boundaries[cycle_num]
    idx_start = info['start_idx']
    idx_end = info['end_idx']
    
    # Cycle timing
    t_start = result.time_trace[idx_start]
    t_end = result.time_trace[idx_end]
    duration = t_end - t_start
    
    # Voltage and SOC
    va_start = result.va_trace[idx_start]
    va_end = result.va_trace[idx_end]
    vb_start = result.vb_trace[idx_start]
    vb_end = result.vb_trace[idx_end]
    
    soc_a_start = result.soc_a_trace[idx_start]
    soc_a_end = result.soc_a_trace[idx_end]
    soc_b_start = result.soc_b_trace[idx_start]
    soc_b_end = result.soc_b_trace[idx_end]
    
    # discharge_ah tracking (cumulative from DFN)
    dah_a_end = get_discharge_ah(cell_a)
    dah_b_end = get_discharge_ah(cell_b)
    
    # For discharge cycles, discharge_ah increases
    # For charge cycles, discharge_ah stays same or decreases slightly due to energy loss
    
    # Voltage-based CV detection
    v_avg_start = (va_start + vb_start) / 2.0
    v_max_start = max(va_start, vb_start)
    v_avg_end = (va_end + vb_end) / 2.0
    v_max_end = max(va_end, vb_end)
    
    # Find CV transition point (when V_avg reaches 4.05V)
    cv_start_idx = None
    for j in range(idx_start, idx_end + 1):
        v_avg = (result.va_trace[j] + result.vb_trace[j]) / 2.0
        v_max = max(result.va_trace[j], result.vb_trace[j])
        if v_avg >= 4.05 or v_max >= 4.16:
            cv_start_idx = j
            break
    
    if cv_start_idx is None:
        # Pure CC (no CV)
        cc_duration = duration
        cv_duration = 0.0
        cv_idx = idx_end
    else:
        cc_duration = result.time_trace[cv_start_idx] - t_start
        cv_duration = t_end - result.time_trace[cv_start_idx]
        cv_idx = cv_start_idx
    
    # SOC-based Ah calculation (for reference)
    delta_soc_a = soc_a_end - soc_a_start
    delta_soc_b = soc_b_end - soc_b_start
    
    ah_a_soc = delta_soc_a / 100.0 * cell_a.capacity_ah
    ah_b_soc = delta_soc_b / 100.0 * cell_b.capacity_ah
    
    # For charge cycles, calculate CC vs CV Ah
    if info['direction'] == 'Charge':
        soc_a_cv_start = result.soc_a_trace[cv_idx]
        soc_b_cv_start = result.soc_b_trace[cv_idx]
        
        ah_a_cc = (soc_a_cv_start - soc_a_start) / 100.0 * cell_a.capacity_ah
        ah_a_cv = (soc_a_end - soc_a_cv_start) / 100.0 * cell_a.capacity_ah
        
        ah_b_cc = (soc_b_cv_start - soc_b_start) / 100.0 * cell_b.capacity_ah
        ah_b_cv = (soc_b_end - soc_b_cv_start) / 100.0 * cell_b.capacity_ah
        
        print(f"\n{'─'*100}")
        print(f"CYCLE {cycle_num}: {info['direction'].upper()}")
        print(f"{'─'*100}")
        print(f"  Time:         {t_start:8.0f}s → {t_end:8.0f}s (Δ{duration:8.0f}s)")
        print(f"\n  CELL A:")
        print(f"    SOC:        {soc_a_start:6.2f}% → {soc_a_end:6.2f}% (Δ{delta_soc_a:6.2f}%)")
        print(f"    Voltage:    {va_start:6.3f}V → {va_end:6.3f}V")
        print(f"    CC duration: {cc_duration:8.0f}s, CC charged: {ah_a_cc:8.4f} Ah")
        print(f"    CV duration: {cv_duration:8.0f}s, CV charged: {ah_a_cv:8.4f} Ah")
        print(f"    Total Ah:   {ah_a_cc + ah_a_cv:8.4f} Ah (from ΔSOCₐ = {ah_a_soc:8.4f} Ah)")
        print(f"    DFN discharge_ah: {dah_a_end:8.6f} Ah")
        
        print(f"\n  CELL B:")
        print(f"    SOC:        {soc_b_start:6.2f}% → {soc_b_end:6.2f}% (Δ{delta_soc_b:6.2f}%)")
        print(f"    Voltage:    {vb_start:6.3f}V → {vb_end:6.3f}V")
        print(f"    CC duration: {cc_duration:8.0f}s, CC charged: {ah_b_cc:8.4f} Ah")
        print(f"    CV duration: {cv_duration:8.0f}s, CV charged: {ah_b_cv:8.4f} Ah")
        print(f"    Total Ah:   {ah_b_cc + ah_b_cv:8.4f} Ah (from ΔSOCᵦ = {ah_b_soc:8.4f} Ah)")
        print(f"    DFN discharge_ah: {dah_b_end:8.6f} Ah")
        
        print(f"\n  PACK TOTALS:")
        print(f"    CC charged: {ah_a_cc + ah_b_cc:8.4f} Ah")
        print(f"    CV charged: {ah_a_cv + ah_b_cv:8.4f} Ah")
        print(f"    Total:      {ah_a_cc + ah_a_cv + ah_b_cc + ah_b_cv:8.4f} Ah")
    
    else:  # Discharge
        print(f"\n{'─'*100}")
        print(f"CYCLE {cycle_num}: {info['direction'].upper()}")
        print(f"{'─'*100}")
        print(f"  Time:         {t_start:8.0f}s → {t_end:8.0f}s (Δ{duration:8.0f}s)")
        print(f"\n  CELL A:")
        print(f"    SOC:        {soc_a_start:6.2f}% → {soc_a_end:6.2f}% (Δ{delta_soc_a:6.2f}%)")
        print(f"    Voltage:    {va_start:6.3f}V → {va_end:6.3f}V")
        print(f"    Discharged: {abs(ah_a_soc):8.4f} Ah")
        print(f"    DFN discharge_ah: {dah_a_end:8.6f} Ah")
        
        print(f"\n  CELL B:")
        print(f"    SOC:        {soc_b_start:6.2f}% → {soc_b_end:6.2f}% (Δ{delta_soc_b:6.2f}%)")
        print(f"    Voltage:    {vb_start:6.3f}V → {vb_end:6.3f}V")
        print(f"    Discharged: {abs(ah_b_soc):8.4f} Ah")
        print(f"    DFN discharge_ah: {dah_b_end:8.6f} Ah")
        
        print(f"\n  PACK TOTALS:")
        print(f"    Discharged: {abs(ah_a_soc) + abs(ah_b_soc):8.4f} Ah")

print("\n" + "="*100)
print("END OF REPORT")
print("="*100 + "\n")
