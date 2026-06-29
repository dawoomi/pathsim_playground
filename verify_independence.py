"""
Verify Cell A and Cell B are truly independent DFN instances.

Checks:
1. SOC_A and SOC_B are independently calculated
2. Cell A and Cell B use separate DFN solution objects (different id())
3. soc_a_trace and soc_b_trace originate from different values
4. Discharge capacity used for SOC calculation differs between cells
"""

from pathsim import Connection
from current_block import CurrentSource
from pybamm_cell_model import PyBaMMCellModel
from parallel_pack_block import ParallelPackBlock
from simulation_engine import run_simulation

# === Setup: intentionally different capacities and initial SOC to force divergence ===
CELL_A_CAPACITY = 3.0
CELL_B_CAPACITY = 2.5   # Different capacity → different SOC at same current
CELL_A_SOC = 100.0
CELL_B_SOC = 80.0       # Different initial SOC → immediate divergence

cell_a = PyBaMMCellModel(capacity_ah=CELL_A_CAPACITY, initial_soc_pct=CELL_A_SOC, parameter_set='Chen2020')
cell_b = PyBaMMCellModel(capacity_ah=CELL_B_CAPACITY, initial_soc_pct=CELL_B_SOC, parameter_set='Chen2020')

# ── Check 1: solution objects are separate ──────────────────────────────────────
print("=" * 70)
print("CHECK 1: Are Cell A and Cell B separate DFN instances?")
print("=" * 70)
print(f"  cell_a object id:       {id(cell_a)}")
print(f"  cell_b object id:       {id(cell_b)}")
print(f"  Same object?            {cell_a is cell_b}")
print(f"  cell_a._sim id:         {id(cell_a._sim)}")
print(f"  cell_b._sim id:         {id(cell_b._sim)}")
print(f"  Same _sim?              {cell_a._sim is cell_b._sim}")
print(f"  cell_a._solution id:    {id(cell_a._solution)}")
print(f"  cell_b._solution id:    {id(cell_b._solution)}")
print(f"  Same _solution?         {cell_a._solution is cell_b._solution}")
print(f"  cell_a.capacity_ah:     {cell_a.capacity_ah}")
print(f"  cell_b.capacity_ah:     {cell_b.capacity_ah}")
print()

# ── Check 2: initial SOC is different ──────────────────────────────────────────
print("=" * 70)
print("CHECK 2: Initial SOC independent?")
print("=" * 70)

def get_discharge_ah(cell):
    try:
        return float(cell._solution["Discharge capacity [A.h]"].entries[-1])
    except Exception:
        return float('nan')

soc_a_init = cell_a.get_soc()
soc_b_init = cell_b.get_soc()
dah_a_init = get_discharge_ah(cell_a)
dah_b_init = get_discharge_ah(cell_b)

print(f"  Cell A SOC:             {soc_a_init:.4f}%")
print(f"  Cell B SOC:             {soc_b_init:.4f}%")
print(f"  SOC same?               {abs(soc_a_init - soc_b_init) < 1e-6}")
print(f"  Cell A Discharge Ah:    {dah_a_init:.6f} Ah")
print(f"  Cell B Discharge Ah:    {dah_b_init:.6f} Ah")
print()

# ── Run 2-cycle simulation ──────────────────────────────────────────────────────
src = CurrentSource(current=3.0)
pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b, current_sharing_source='Placeholder Resistance')
blocks = [src, pack]
connections = [Connection(src[0], pack[0])]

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

# ── Per-cycle boundary report ───────────────────────────────────────────────────
print()
print("=" * 70)
print("PER-CYCLE REPORT")
print("=" * 70)

cycles_done = result.completed_cycles
for cyc in range(1, cycles_done + 1):
    indices = [i for i, c in enumerate(result.cycle_index_trace) if c == cyc]
    if not indices:
        continue

    i_start = indices[0]
    i_end   = indices[-1]

    # Discharge capacity is tracked inside each cell object directly
    # Reconstruct from SOC + capacity
    def soc_to_dah(soc_pct, initial_soc_pct, capacity_ah):
        return (initial_soc_pct - soc_pct) / 100.0 * capacity_ah

    direction = "Discharge" if result.ia_trace[i_start] > 0 else "Charge (CC/CV)"

    print(f"\n{'─'*70}")
    print(f"  Cycle {cyc}  [{direction}]  "
          f"t={result.time_trace[i_start]:.0f}s → {result.time_trace[i_end]:.0f}s")
    print(f"{'─'*70}")

    for label, cap, soc_start, soc_end, v_start, v_end, i_start_a, i_end_a in [
        ("Cell A",
         cell_a.capacity_ah,
         result.soc_a_trace[i_start], result.soc_a_trace[i_end],
         result.va_trace[i_start],    result.va_trace[i_end],
         result.ia_trace[i_start],    result.ia_trace[i_end]),
        ("Cell B",
         cell_b.capacity_ah,
         result.soc_b_trace[i_start], result.soc_b_trace[i_end],
         result.vb_trace[i_start],    result.vb_trace[i_end],
         result.ib_trace[i_start],    result.ib_trace[i_end]),
    ]:
        # Estimate cycle-internal discharge_ah from SOC swing
        delta_soc = abs(soc_end - soc_start)
        cycle_ah  = delta_soc / 100.0 * cap

        print(f"  {label}:")
        print(f"    capacity:          {cap:.3f} Ah")
        print(f"    SOC start → end:   {soc_start:.3f}% → {soc_end:.3f}%  (Δ{delta_soc:.3f}%)")
        print(f"    discharge_ah (Δ):  {cycle_ah:.4f} Ah")
        print(f"    voltage start→end: {v_start:.4f}V → {v_end:.4f}V")
        print(f"    current start→end: {i_start_a:.4f}A → {i_end_a:.4f}A")

# ── Check 3: soc_a_trace != soc_b_trace ────────────────────────────────────────
print()
print("=" * 70)
print("CHECK 3: Are soc_a_trace and soc_b_trace independent?")
print("=" * 70)

diff_count = sum(1 for a, b in zip(result.soc_a_trace, result.soc_b_trace) if abs(a - b) > 1e-6)
total = len(result.soc_a_trace)
max_diff = max(abs(a - b) for a, b in zip(result.soc_a_trace, result.soc_b_trace))

print(f"  Total steps:                {total}")
print(f"  Steps where SOC_A ≠ SOC_B: {diff_count} / {total}")
print(f"  Max |SOC_A - SOC_B|:        {max_diff:.4f}%")
print(f"  Traces are independent:     {diff_count > 0}")

# ── Check 4: solution objects diverge after simulation ─────────────────────────
print()
print("=" * 70)
print("CHECK 4: DFN solution objects are independent after simulation?")
print("=" * 70)

sol_a_id_final = id(cell_a._solution)
sol_b_id_final = id(cell_b._solution)
dah_a_final = get_discharge_ah(cell_a)
dah_b_final = get_discharge_ah(cell_b)
v_a_final = cell_a.get_voltage()
v_b_final = cell_b.get_voltage()
soc_a_final = cell_a.get_soc()
soc_b_final = cell_b.get_soc()

print(f"  cell_a._solution id:        {sol_a_id_final}")
print(f"  cell_b._solution id:        {sol_b_id_final}")
print(f"  Same solution object?       {cell_a._solution is cell_b._solution}")
print()
print(f"  Cell A:  capacity={cell_a.capacity_ah:.3f}Ah  discharge_ah={dah_a_final:.4f}  SOC={soc_a_final:.4f}%  V={v_a_final:.4f}V")
print(f"  Cell B:  capacity={cell_b.capacity_ah:.3f}Ah  discharge_ah={dah_b_final:.4f}  SOC={soc_b_final:.4f}%  V={v_b_final:.4f}V")
print()
print(f"  Discharge Ah differs:       {abs(dah_a_final - dah_b_final) > 1e-6}")
print(f"  SOC differs:                {abs(soc_a_final - soc_b_final) > 1e-6}")
print(f"  Voltage differs:            {abs(v_a_final - v_b_final) > 1e-6}")

# ── Final verdict ───────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("VERDICT")
print("=" * 70)
checks = {
    "1. Separate DFN sim objects":        cell_a._sim is not cell_b._sim,
    "2. Separate solution objects (end)":  cell_a._solution is not cell_b._solution,
    "3. soc_a_trace != soc_b_trace":      diff_count > 0,
    "4. Discharge Ah differs between cells": abs(dah_a_final - dah_b_final) > 1e-6,
}
all_pass = True
for desc, passed in checks.items():
    status = "PASS" if passed else "FAIL"
    print(f"  [{status}] {desc}")
    if not passed:
        all_pass = False

print()
print(f"  Overall: {'ALL CHECKS PASSED' if all_pass else 'SOME CHECKS FAILED'}")
