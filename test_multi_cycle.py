"""Quick test: Multi-cycle with new OR condition."""

from pathsim import Connection, Simulation
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from pybamm_cell_model import PyBaMMCellModel
from simulation_engine import run_simulation

print("=" * 70)
print("TEST: 3-cycle simulation with Charge OR condition (not AND)")
print("=" * 70)

# Setup - CORRECT blocks and connections
cell_a = PyBaMMCellModel(capacity_ah=3.2, initial_soc_pct=95.0, parameter_set='Chen2020')
cell_b = PyBaMMCellModel(capacity_ah=2.9, initial_soc_pct=95.0, parameter_set='Chen2020')

current_source = CurrentSource(current=6.1)
pack = ParallelPackBlock(
    cell_a=cell_a, 
    cell_b=cell_b, 
    current_sharing_source='DFN Effective Resistance'
)

# Create blocks and connections for Simulation
blocks = [current_source, pack]
connections = [Connection(current_source[0], pack[0])]

# Run 3-cycle simulation
print("\nRunning 3-cycle simulation...")
print("  - Discharge: 6.1 A (to 20% SOC)")
print("  - Charge: -6.1 A (to 80% SOC)")
print("  - Max Cycle Time: 15000 seconds")
print("  - Charge ends when: Cell A >= 80% OR Cell B >= 80% (not both)")

result = run_simulation(
    blocks=blocks,
    connections=connections,
    current_source=current_source,
    parallel_pack=pack,
    dt=1.0,
    simulation_mode='Alternating Cycle',
    sim_duration=None,
    max_cycle_time=15000.0,
    pack_current=6.1,
    cycle_count=3,
    alternate_charge_discharge=True,
    soc_lower_bound=20.0,
    soc_upper_bound=80.0,
)

print("\n" + "=" * 70)
print("RESULT")
print("=" * 70)
print(f"Completed cycles: {result.completed_cycles}")
print(f"Stop reason: {result.stop_reason}")
print(f"Total steps: {len(result.time_trace)}")
print(f"Total time: {result.time_trace[-1]:.1f} s" if result.time_trace else "No data")
print(f"\nCycle end reasons recorded:")
for i, reason in enumerate(result.cycle_reasons):
    print(f"  Cycle {i+1}: {reason}")

print(f"\nFinal SOC:")
print(f"  Cell A: {result.soc_a_trace[-1]:.2f}%")
print(f"  Cell B: {result.soc_b_trace[-1]:.2f}%")
