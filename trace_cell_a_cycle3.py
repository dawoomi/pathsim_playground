"""
Deep trace: Why does Cell A freeze at Cycle 3?
Patch cell_a.update() to print every step during Cycle 3.
"""
from pathsim import Connection
from current_block import CurrentSource
from pybamm_cell_model import PyBaMMCellModel
from parallel_pack_block import ParallelPackBlock
from simulation_engine import (
    run_simulation, _record_step, _CHARGE_VOLTAGE_CV_START_V,
    _calculate_cv_charge_current, _check_cv_termination,
    _cycle_end_reason, _get_current_soc, _current_for_cycle
)
from pathsim import Simulation

CELL_A_CAPACITY = 3.0
CELL_B_CAPACITY = 2.5
cell_a = PyBaMMCellModel(capacity_ah=CELL_A_CAPACITY, initial_soc_pct=100.0, parameter_set='Chen2020')
cell_b = PyBaMMCellModel(capacity_ah=CELL_B_CAPACITY, initial_soc_pct=80.0,  parameter_set='Chen2020')

# Monkey-patch cell_a.update to trace Cycle 3 steps
_original_update = cell_a.update.__class__
_step_global = [0]
_tracing = [False]

_orig_update = PyBaMMCellModel.update

def _traced_update(self, current, dt):
    step = _step_global[0]
    _step_global[0] += 1
    if self is not cell_a:
        return _orig_update(self, current, dt)

    if not _tracing[0]:
        return _orig_update(self, current, dt)

    import pybamm
    soc_before = self.soc_pct
    v_before = self._voltage_v
    try:
        sol = self._sim.step(
            float(dt),
            starting_solution=self._solution,
            inputs={self._current_input_name: float(current)},
            save=False,
        )
        dah_after = float(sol["Discharge capacity [A.h]"].entries[-1])
        v_after = float(sol["Terminal voltage [V]"].entries[-1])
        soc_after = self._initial_soc_pct - (dah_after / self.capacity_ah) * 100.0
        soc_after = max(0.0, min(100.0, soc_after))
        print(f"  [step {step:4d}] I={current:+.4f}A  "
              f"V: {v_before:.4f}→{v_after:.4f}  "
              f"SOC: {soc_before:.4f}%→{soc_after:.4f}%  "
              f"dAh={dah_after:.6f}")
        # Store the step
        self._solution = sol
        self._voltage_v = v_after
        self.soc_pct = soc_after
    except Exception as exc:
        print(f"  [step {step:4d}] I={current:+.4f}A  EXCEPTION: {exc}")

PyBaMMCellModel.update = _traced_update

src = CurrentSource(current=3.0)
pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b, current_sharing_source='Placeholder Resistance')
blocks = [src, pack]
connections = [Connection(src[0], pack[0])]

sim = Simulation(blocks, connections=connections, dt=30.0)
sim.reset(0.0)

# === Cycle 1: Discharge ===
print("=== Cycle 1: Discharge ===")
src.current = 3.0
elapsed = 0.0
for _ in range(300):
    sim.timestep(dt=30.0, adaptive=False)
    elapsed += 30.0
    soc_a = float(pack.outputs[2])
    soc_b = float(pack.outputs[3])
    if soc_a <= 0.0 or soc_b <= 0.0:
        print(f"  Cycle 1 end: t={elapsed:.0f}s  SOC_A={soc_a:.3f}%  SOC_B={soc_b:.3f}%")
        break

# === Cycle 2: Charge CC/CV ===
print("\n=== Cycle 2: Charge (CC/CV) ===")
src.current = -3.0
cv_active = False
cv_dur = 0.0
for _ in range(400):
    sim.timestep(dt=30.0, adaptive=False)
    elapsed += 30.0
    soc_a = float(pack.outputs[2])
    soc_b = float(pack.outputs[3])
    va = float(pack.cell_a.get_voltage())
    vb = float(pack.cell_b.get_voltage())
    ia = float(pack.outputs[0])
    ib = float(pack.outputs[1])
    v_avg = (va + vb) / 2.0
    if v_avg >= _CHARGE_VOLTAGE_CV_START_V:
        if not cv_active:
            cv_active = True
            cv_dur = 0.0
            print(f"  Cycle 2 CV entered: t={elapsed:.0f}s  SOC_A={soc_a:.3f}%  SOC_B={soc_b:.3f}%")
        cv_dur += 30.0
        i_cv = _calculate_cv_charge_current(va, vb, 3.0, cell_a.capacity_ah)
        src.current = -i_cv
        term = _check_cv_termination(va, vb, ia, ib, cv_dur, cell_a.capacity_ah)
        if term:
            print(f"  Cycle 2 CV end:   t={elapsed:.0f}s  SOC_A={soc_a:.3f}%  SOC_B={soc_b:.3f}%")
            print(f"  {term}")
            break
    if soc_a >= 100.0 or soc_b >= 100.0:
        print(f"  Cycle 2 SOC end:  t={elapsed:.0f}s  SOC_A={soc_a:.3f}%  SOC_B={soc_b:.3f}%")
        break

print(f"\n  --- State entering Cycle 3 ---")
print(f"  Cell A: SOC={cell_a.soc_pct:.4f}%  V={cell_a.get_voltage():.4f}V  pybamm_enabled={cell_a._pybamm_enabled}")
print(f"  Cell B: SOC={cell_b.soc_pct:.4f}%  V={cell_b.get_voltage():.4f}V  pybamm_enabled={cell_b._pybamm_enabled}")

dah_a = float(cell_a._solution["Discharge capacity [A.h]"].entries[-1])
dah_b = float(cell_b._solution["Discharge capacity [A.h]"].entries[-1])
print(f"  Cell A discharge_ah: {dah_a:.6f} Ah")
print(f"  Cell B discharge_ah: {dah_b:.6f} Ah")

# === Cycle 3: Discharge — trace every step ===
print("\n=== Cycle 3: Discharge (tracing Cell A every 10 steps) ===")
src.current = 3.0
_tracing[0] = True

# print header
print(f"  {'step':>5} {'I_A':>8} {'V_A_before':>11} {'V_A_after':>11} {'SOC_A_before':>13} {'SOC_A_after':>13} {'dAh':>10}")

for i in range(80):
    # Just call sim.timestep which triggers update() through pathsim
    sim.timestep(dt=30.0, adaptive=False)
    elapsed += 30.0
    soc_a = float(pack.outputs[2])
    soc_b = float(pack.outputs[3])
    va = float(cell_a.get_voltage())
    vb = float(cell_b.get_voltage())
    if soc_a <= 0.0 or soc_b <= 0.0:
        print(f"\n  Cycle 3 end: t={elapsed:.0f}s  SOC_A={soc_a:.3f}%  SOC_B={soc_b:.3f}%")
        break
