"""
Diagnose: Reproduce exact app.py simulation flow for DFN charge
Simulate exactly as app.py does: Full Cycle Mode, alternating charge/discharge
"""

from pathsim import Connection, Simulation
from current_block import CurrentSource
from pybamm_cell_model import PyBaMMCellModel
from parallel_pack_block import ParallelPackBlock
from simulation_engine import run_simulation

# === Exact UI settings from screenshot ===
pack_current_magnitude = 1.00  # C-rate
cell_a_capacity_ah = 3.00
cell_b_capacity_ah = 3.00
cell_a_initial_soc = 100.0
cell_b_initial_soc = 100.0
cycle_count = 6
max_cycle_time = 20000.0
soc_lower_bound = 0.0
soc_upper_bound = 100.0
alternate = True  # Charge/Discharge Continuous

# === Build system ===
cell_a = PyBaMMCellModel(
    capacity_ah=cell_a_capacity_ah,
    initial_soc_pct=cell_a_initial_soc,
    parameter_set='Chen2020'
)
cell_b = PyBaMMCellModel(
    capacity_ah=cell_b_capacity_ah,
    initial_soc_pct=cell_b_initial_soc,
    parameter_set='Chen2020'
)

src = CurrentSource(current=pack_current_magnitude * cell_a_capacity_ah)
pack = ParallelPackBlock(
    cell_a=cell_a,
    cell_b=cell_b,
    current_sharing_source='Placeholder Resistance'
)

blocks = [src, pack]
connections = [Connection(src[0], pack[0])]

# === Run exactly as app.py does ===
print("=" * 90)
print("Running FULL CYCLE simulation matching app.py settings:")
print(f"  Cell A/B capacity: {cell_a_capacity_ah} Ah")
print(f"  Initial SOC: {cell_a_initial_soc}% (both cells)")
print(f"  Pack C-rate: {pack_current_magnitude} C")
print(f"  SOC bounds: {soc_lower_bound}% ~ {soc_upper_bound}%")
print(f"  Cycles: {cycle_count}, Max time per cycle: {max_cycle_time}s")
print(f"  Cycle pattern: Charge/Discharge alternating")
print("=" * 90)

result = run_simulation(
    blocks=blocks,
    connections=connections,
    current_source=src,
    parallel_pack=pack,
    dt=30.0,
    simulation_mode="Full Cycle Mode",
    sim_duration=None,
    max_cycle_time=max_cycle_time,
    pack_current=pack_current_magnitude * cell_a_capacity_ah,  # 1C * 3Ah = 3A
    cycle_count=cycle_count,
    alternate_charge_discharge=alternate,
    soc_lower_bound=soc_lower_bound,
    soc_upper_bound=soc_upper_bound,
)

print("\n" + "=" * 90)
print("RESULTS")
print("=" * 90)
print(f"Completed cycles: {result.completed_cycles}/{cycle_count}")
print(f"Stop reason: {result.stop_reason}")
print(f"Total steps recorded: {len(result.time_trace)}")
print()

# Show cycle boundaries
print("CYCLE TERMINATION REASONS:")
for reason in result.cycle_reasons:
    print(f"  {reason}")

# Show key checkpoints
print("\nKEY CHECKPOINTS (every 40 steps):")
print(f"{'Step':>5} {'Time[s]':>8} {'Cycle':>6} {'SOC_A%':>8} {'SOC_B%':>8} {'V_A':>7} {'V_B':>7}")
print("=" * 60)
for i in range(0, len(result.time_trace), 40):
    cycle = result.cycle_index_trace[i]
    t = result.time_trace[i]
    soc_a = result.soc_a_trace[i]
    soc_b = result.soc_b_trace[i]
    va = result.va_trace[i]
    vb = result.vb_trace[i]
    print(f"{i:>5d} {t:>8.1f} {cycle:>6d} {soc_a:>8.2f} {soc_b:>8.2f} {va:>7.4f} {vb:>7.4f}")

# Show final state
print("\nFINAL STATE:")
i_final = len(result.time_trace) - 1
if i_final >= 0:
    print(f"  Time: {result.time_trace[i_final]:.1f} s")
    print(f"  Cycle: {result.cycle_index_trace[i_final]}")
    print(f"  SOC_A: {result.soc_a_trace[i_final]:.2f}%")
    print(f"  SOC_B: {result.soc_b_trace[i_final]:.2f}%")
    print(f"  V_A: {result.va_trace[i_final]:.4f} V")
    print(f"  V_B: {result.vb_trace[i_final]:.4f} V")

# Find where charge stopped
print("\n" + "=" * 90)
print("CHARGE CYCLE ANALYSIS")
print("=" * 90)
for cycle_num in [1, 2, 3]:  # Check first 3 charge cycles
    # Charge is cycles 1, 3, 5, ... (odd when using 0-indexed)
    if (cycle_num - 1) % 2 == 1:  # 1-indexed: cycle 2, 4, 6 are charge
        continue
    
    charge_indices = [i for i in range(len(result.cycle_index_trace))
                      if result.cycle_index_trace[i] == cycle_num]
    
    if not charge_indices:
        continue
    
    start_idx = charge_indices[0]
    end_idx = charge_indices[-1]
    
    print(f"\nCycle {cycle_num} (Charge):")
    print(f"  Start: SOC_A={result.soc_a_trace[start_idx]:.2f}%, " 
          f"SOC_B={result.soc_b_trace[start_idx]:.2f}%, "
          f"V_A={result.va_trace[start_idx]:.4f}V, "
          f"V_B={result.vb_trace[start_idx]:.4f}V")
    print(f"  End:   SOC_A={result.soc_a_trace[end_idx]:.2f}%, "
          f"SOC_B={result.soc_b_trace[end_idx]:.2f}%, "
          f"V_A={result.va_trace[end_idx]:.4f}V, "
          f"V_B={result.vb_trace[end_idx]:.4f}V")
    print(f"  Duration: {result.time_trace[end_idx] - result.time_trace[start_idx]:.1f}s")
    print(f"  Reason: {[r for r in result.cycle_reasons if f'Cycle {cycle_num}' in r]}")
