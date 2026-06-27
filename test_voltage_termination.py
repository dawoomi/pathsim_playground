"""Quick test with LookupCellModel to verify voltage-based charge termination."""

from pathsim import Connection
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from cell_model import LookupCellModel
from cell_profiles import CELL_PROFILES
from simulation_engine import run_simulation

profA = CELL_PROFILES["Mahimahi_T_25C"]
profB = CELL_PROFILES["Cos_25C"]

cell_a = LookupCellModel(capacity_ah=profA["capacity_ah"], initial_soc_pct=95.0,
                         resistance_offset_ohm=0.0, soc_dcir_table=profA["soc_dcir_ohm"])
cell_b = LookupCellModel(capacity_ah=profB["capacity_ah"], initial_soc_pct=95.0,
                         resistance_offset_ohm=0.0, soc_dcir_table=profB["soc_dcir_ohm"])

current_source = CurrentSource(current=6.1)
pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b)

blocks = [current_source, pack]
connections = [Connection(current_source[0], pack[0])]

result = run_simulation(
    blocks=blocks, connections=connections,
    current_source=current_source, parallel_pack=pack,
    dt=1.0, simulation_mode='Alternating Cycle',
    sim_duration=None, max_cycle_time=20000.0, pack_current=6.1,
    cycle_count=6, alternate_charge_discharge=True,
    soc_lower_bound=20.0, soc_upper_bound=80.0,
)

print(f"Completed cycles: {result.completed_cycles}")
print(f"Stop reason: {result.stop_reason}")
for i, r in enumerate(result.cycle_reasons):
    print(f"  Cycle {i+1}: {r}")
