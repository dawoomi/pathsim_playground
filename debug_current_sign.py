#!/usr/bin/env python3
"""
Debug: Check actual current values in trace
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

print("Running simulation...")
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

print("\n" + "="*80)
print("SAMPLE: Charge Cycle 2 (first 10 steps)")
print("="*80)

# Get Cycle 2 indices
indices = [i for i, c in enumerate(result.cycle_index_trace) if c == 2]
if indices:
    idx_start = indices[0]
    print(f"\nCycle 2 starts at index {idx_start}\n")
    print(f"{'Step':<5} {'Time':<10} {'SOC_A':<10} {'SOC_B':<10} {'Va':<8} {'Vb':<8} {'Ia':<10} {'Ib':<10}")
    print("-" * 80)
    
    for i, step_idx in enumerate(indices[:10]):
        print(f"{i:<5} {result.time_trace[step_idx]:<10.1f} "
              f"{result.soc_a_trace[step_idx]:<10.2f} {result.soc_b_trace[step_idx]:<10.2f} "
              f"{result.va_trace[step_idx]:<8.3f} {result.vb_trace[step_idx]:<8.3f} "
              f"{result.ia_trace[step_idx]:<10.4f} {result.ib_trace[step_idx]:<10.4f}")

print("\n" + "="*80)
print("SAMPLE: Charge Cycle 2 (last 10 steps)")
print("="*80)

if len(indices) >= 10:
    print(f"\nCycle 2 ends at index {indices[-1]}\n")
    print(f"{'Step':<5} {'Time':<10} {'SOC_A':<10} {'SOC_B':<10} {'Va':<8} {'Vb':<8} {'Ia':<10} {'Ib':<10}")
    print("-" * 80)
    
    for i, step_idx in enumerate(indices[-10:]):
        print(f"{i:<5} {result.time_trace[step_idx]:<10.1f} "
              f"{result.soc_a_trace[step_idx]:<10.2f} {result.soc_b_trace[step_idx]:<10.2f} "
              f"{result.va_trace[step_idx]:<8.3f} {result.vb_trace[step_idx]:<8.3f} "
              f"{result.ia_trace[step_idx]:<10.4f} {result.ib_trace[step_idx]:<10.4f}")

# Calculate actual current-based Ah with correct sign
print("\n" + "="*80)
print("CURRENT INTEGRATION CHECK")
print("="*80)

dt = 30.0
ah_a_cc = 0.0
ah_b_cc = 0.0

for step_idx in indices:
    ah_a_cc += result.ia_trace[step_idx] * dt / 3600.0
    ah_b_cc += result.ib_trace[step_idx] * dt / 3600.0

print(f"\nCell A: Integrated current = {ah_a_cc:+.4f} Ah")
print(f"Cell B: Integrated current = {ah_b_cc:+.4f} Ah")
print(f"Pack Total: {ah_a_cc + ah_b_cc:+.4f} Ah")

print(f"\n(If negative, current is being recorded as discharge direction)")
print(f"(Need to verify charge cycle current direction in simulation_engine.py)")
