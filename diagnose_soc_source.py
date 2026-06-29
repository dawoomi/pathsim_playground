"""
DFN Validation: Investigate SOC source vs Voltage source.
Print per-step: DFN Discharge Capacity, Terminal Voltage, reported SOC.
Determine if SOC is from DFN state or just Coulomb counting.
"""

from pathsim import Connection
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from pybamm_cell_model import PyBaMMCellModel

cell = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=100.0, parameter_set='Chen2020')

print("=" * 75)
print("DFN SOC SOURCE INVESTIGATION")
print("=" * 75)
print(f"_initial_soc_pct = {cell._initial_soc_pct}")
print(f"capacity_ah      = {cell.capacity_ah}")
print()

# Check what PyBaMM variables are available
print("Available SOC-related variables in solution:")
sol = cell._solution
for var in ["Discharge capacity [A.h]",
            "X-averaged negative electrode stoichiometry",
            "X-averaged positive electrode stoichiometry",
            "Negative electrode SOC",
            "Average negative electrode stoichiometry",]:
    try:
        val = float(sol[var].entries[-1])
        print(f"  ✓ '{var}' = {val:.8f}")
    except Exception as e:
        print(f"  ✗ '{var}' → {type(e).__name__}")
print()

# ─── DISCHARGE: 50 steps at +3A ──────────────────────────────────────────────
print("─" * 75)
print("DISCHARGE PHASE: 3.0 A, 50 steps × 60s = 3000s")
print(f"{'Step':>5}  {'Discharge_Ah':>14}  {'Voltage_V':>10}  {'SOC_formula%':>14}  {'get_soc()%':>11}")
print("─" * 75)

current_source = CurrentSource(current=3.0)
pack = ParallelPackBlock(cell_a=cell,
                        cell_b=PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=100.0),
                        current_sharing_source='Placeholder Resistance')

from pathsim import Simulation
sim = Simulation([current_source, pack],
                 connections=[Connection(current_source[0], pack[0])], dt=60.0)
sim.reset(0.0)

pack.inputs[0] = 3.0
for step in range(50):
    sim.timestep(dt=60.0, adaptive=False)

    sol = cell._solution
    try:
        discharge_ah = float(sol["Discharge capacity [A.h]"].entries[-1])
    except Exception:
        discharge_ah = float("nan")

    voltage = cell.get_voltage()
    soc_formula = cell._initial_soc_pct - (discharge_ah / cell.capacity_ah) * 100.0
    soc_formula = max(0.0, min(100.0, soc_formula))
    soc_reported = cell.get_soc()

    if step % 10 == 0:
        print(f"  {step:>3d}   {discharge_ah:>14.6f}   {voltage:>10.6f}   {soc_formula:>14.4f}   {soc_reported:>11.4f}")

print()

# Check if discharge_ah is truly cumulative (DFN state) or reset
discharge_end = float(cell._solution["Discharge capacity [A.h]"].entries[-1])
expected_coulomb = 3.0 * 50 * 60 / 3600  # 3A × 50steps × 60s / 3600 = 2.5Ah
print(f"After 50 discharge steps:")
print(f"  DFN Discharge capacity : {discharge_end:.6f} Ah")
print(f"  Expected (Coulomb count): {expected_coulomb:.6f} Ah  (3A × 3000s)")
delta = abs(discharge_end - expected_coulomb)
print(f"  Difference             : {delta:.6f} Ah  ({'DFN ≈ Coulomb counting' if delta < 0.05 else 'DFN DIFFERS from simple Coulomb'})")
print()

# ─── CHARGE: 50 steps at -3A ─────────────────────────────────────────────────
print("─" * 75)
print("CHARGE PHASE: -3.0 A, 50 steps × 60s = 3000s")
print(f"{'Step':>5}  {'Discharge_Ah':>14}  {'Voltage_V':>10}  {'SOC_formula%':>14}  {'get_soc()%':>11}")
print("─" * 75)

pack.inputs[0] = -3.0
current_source.current = -3.0

for step in range(50):
    sim.timestep(dt=60.0, adaptive=False)

    sol = cell._solution
    try:
        discharge_ah = float(sol["Discharge capacity [A.h]"].entries[-1])
    except Exception:
        discharge_ah = float("nan")

    voltage = cell.get_voltage()
    soc_formula = cell._initial_soc_pct - (discharge_ah / cell.capacity_ah) * 100.0
    soc_formula = max(0.0, min(100.0, soc_formula))
    soc_reported = cell.get_soc()

    if step % 10 == 0:
        print(f"  {step:>3d}   {discharge_ah:>14.6f}   {voltage:>10.6f}   {soc_formula:>14.4f}   {soc_reported:>11.4f}")

discharge_after_charge = float(cell._solution["Discharge capacity [A.h]"].entries[-1])
print()
print(f"After 50 charge steps:")
print(f"  DFN Discharge capacity : {discharge_after_charge:.6f} Ah")
print(f"  Expected (if continuous): {discharge_end - 2.5:.6f} Ah  ({discharge_end:.3f} - 2.5Ah recharged)")
print(f"  Difference             : {abs(discharge_after_charge - (discharge_end - 2.5)):.6f} Ah")
print()

# ─── CONCLUSION ───────────────────────────────────────────────────────────────
print("=" * 75)
print("CONCLUSION")
print("=" * 75)
print(f"SOC formula: initial_soc_pct({cell._initial_soc_pct:.1f}) - discharge_ah / capacity × 100")
print()
print("SOC source: 'Discharge capacity [A.h]' from DFN solution")
print()
print("Is this Coulomb counting?")
print("  → 'Discharge capacity [A.h]' IS the time-integral of current in PyBaMM.")
print("  → It IS Coulomb counting — just done inside the DFN solver.")
print("  → Voltage is electrochemical (from electrode potentials).")
print("  → SOC is linear (Coulomb counting) → triangular waveform.")
print()
print("Why they differ:")
print("  Voltage: f(Li+ concentration, electrode kinetics) → S-curve, nonlinear")
print("  SOC    : integral(current dt) / capacity × 100   → linear, triangular")
