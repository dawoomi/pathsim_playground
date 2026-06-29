"""
Diagnose: Why does DFN charge stop at ~60% SOC?
Check: DFN step failures, voltage progression, SOC progression
"""

from pathsim import Connection, Simulation
from current_block import CurrentSource
from pybamm_cell_model import PyBaMMCellModel
from parallel_pack_block import ParallelPackBlock

cell_a = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=5.0, parameter_set='Chen2020')
cell_b = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=5.0, parameter_set='Chen2020')

src = CurrentSource(current=-3.0)  # Charge
pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b, current_sharing_source='Placeholder Resistance')

sim = Simulation([src, pack], connections=[Connection(src[0], pack[0])], dt=30.0)
sim.reset(0.0)
pack.inputs[0] = -3.0

print("=" * 85)
print("DFN CHARGE DIAGNOSIS: From 5% SOC, charging at -3A (cell receives -1.5A each)")
print("=" * 85)
print(f"{'Step':>4} {'Time[s]':>8} {'SOC_A%':>8} {'V_A':>8} {'DFN_En?':>8} {'Step_Fail?':>10} {'Discharge_Ah':>12}")
print("=" * 85)

step_failures = 0
last_soc = cell_a.soc_pct
for step in range(400):
    # Check before step
    pybamm_before = cell_a._pybamm_enabled
    
    # Do step
    sim.timestep(dt=30.0, adaptive=False)
    
    # Check after
    pybamm_after = cell_a._pybamm_enabled
    soc_now = cell_a.soc_pct
    v_now = cell_a.get_voltage()
    
    try:
        dah = float(cell_a._solution["Discharge capacity [A.h]"].entries[-1])
    except:
        dah = float('nan')
    
    step_fail = "YES" if pybamm_after == False and pybamm_before == True else "NO"
    if step_fail == "YES":
        step_failures += 1
    
    soc_change = soc_now - last_soc
    
    if step % 40 == 0 or v_now >= 4.19 or step_fail == "YES":
        print(f"  {step:>3d}  {step*30:>7d}  {soc_now:>7.2f}  {v_now:>7.4f}  {str(pybamm_after):>8s}  {step_fail:>10s}  {dah:>12.6f}")
    
    # Termination conditions
    if v_now >= 4.19:
        print(f"\n*** CHARGE TERMINATED: Voltage 4.19V reached at step {step}, SOC={soc_now:.2f}% ***")
        break
    if soc_now >= 100.0:
        print(f"\n*** CHARGE COMPLETED: SOC 100% reached at step {step} ***")
        break
    if step > 300:
        print(f"\n*** TIMEOUT: Still charging at step {step}, SOC={soc_now:.2f}% ***")
        break

print("\n" + "=" * 85)
print("SUMMARY")
print("=" * 85)
print(f"Total step failures: {step_failures}")
print(f"Final SOC: {cell_a.soc_pct:.2f}%")
print(f"Final Voltage: {cell_a.get_voltage():.4f} V")
print(f"DFN enabled: {cell_a._pybamm_enabled}")
print()
print("KEY OBSERVATIONS:")
print("  1. Does SOC increase linearly during charge?")
print("  2. Does voltage follow DFN S-curve?")
print("  3. Does DFN ever fail? (pybamm_enabled becomes False)")
print("  4. Why stop at 60% instead of reaching 4.2V or 100%?")
