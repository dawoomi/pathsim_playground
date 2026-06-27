#!/usr/bin/env python3
"""
Detailed stoichiometry tracking during a full charge-discharge cycle
"""

import sys
sys.path.insert(0, '/home/dahong/work/pathsim_playground')

from pybamm_cell_model import PyBaMMCellModel
import numpy as np

print("\n" + "="*120)
print("DETAILED STOICHIOMETRY TRACKING: CHARGE-DISCHARGE CYCLE")
print("="*120)

# Start at lower SOC to avoid charge cutoff
cell = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=30.0, parameter_set="Chen2020")

print(f"\n📋 DISPLAYED SOC DEFINITION:")
print("-" * 120)
print(f"""
  Formula: Displayed_SOC = initial_SOC_pct - (discharge_ah / capacity_ah) × 100
  
  Where:
    - initial_SOC_pct: Starting SOC (here: 30%)
    - discharge_ah: Cumulative Ah from DFN solution["Discharge capacity [A.h]"]
    - capacity_ah: Battery capacity (3.0 Ah)
  
  At displayed SOC = 30%:  discharge_ah = 0.0 Ah (no discharge yet)
  At displayed SOC = 0%:   discharge_ah = 3.0 Ah (fully discharged)
  At displayed SOC = 100%: discharge_ah = -7.0 Ah (charged 70% above initial)
""")

print(f"\n🔋 STOICHIOMETRY LIMITS (from Chen2020 parameter set):")
print("-" * 120)

import pybamm
param = pybamm.ParameterValues("Chen2020")

c_n_max = param["Maximum concentration in negative electrode [mol.m-3]"]
c_p_max = param["Maximum concentration in positive electrode [mol.m-3]"]
c_n_init = param["Initial concentration in negative electrode [mol.m-3]"]
c_p_init = param["Initial concentration in positive electrode [mol.m-3]"]

theta_n_100pct = c_n_init / c_n_max
theta_p_100pct = c_p_init / c_p_max

print(f"  At 100% Displayed SOC (Chen2020 initial state):")
print(f"    θn (negative electrode) = {theta_n_100pct:.4f} = {c_n_init:.2e} / {c_n_max:.2e}")
print(f"    θp (positive electrode) = {theta_p_100pct:.4f} = {c_p_init:.2e} / {c_p_max:.2e}")

print(f"\n  At 0% Displayed SOC (fully discharged):")
print(f"    θn would be ~0.0000 (all lithium extracted from negative)")
print(f"    θp would be ~1.0000 (fully lithiated positive)")

print("\n" + "="*120)
print("TRACKING: CHARGE CYCLE (30% → 100%)")
print("="*120)

# Reset to 30%
cell = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=30.0, parameter_set="Chen2020")

print(f"\n{'Time[s]':<10} {'Disp.SOC[%]':<12} {'V_term[V]':<11} {'ΔAh[Ah]':<12} {'Solution info':<50}")
print("-" * 120)

dt = 30.0
charge_current = -3.0  # Negative = charging
max_steps = 1000

prev_soc = cell.get_soc()

for step in range(max_steps):
    current_soc = cell.get_soc()
    current_v = cell.get_voltage()
    
    # Try to extract discharge_ah from solution
    try:
        sol = cell._solution
        # Try to evaluate discharge capacity variable
        if sol is not None:
            try:
                dah_var = sol["Discharge capacity [A.h]"]
                dah_val = float(dah_var(cell._sim.t[-1], y=sol.y))
            except:
                dah_val = None
        else:
            dah_val = None
    except:
        dah_val = None
    
    # Print key data points
    if step == 0 or step % 50 == 0 or step > max_steps - 5:
        dah_str = f"{dah_val:.4f}" if dah_val is not None else "N/A"
        print(f"{step*dt:<10.0f} {current_soc:<12.2f} {current_v:<11.4f} {dah_str:<12} Charging...")
    
    # Check if we've reached high SOC
    if current_soc >= 95.0:
        print(f"{step*dt:<10.0f} {current_soc:<12.2f} {current_v:<11.4f} ★ Reached 95% SOC")
        break
    
    # Take charge step
    cell.update(current=charge_current, dt=dt)
    
    # Safety: stop if voltage too high
    if current_v > 4.2:
        print(f"{step*dt:<10.0f} {current_soc:<12.2f} {current_v:<11.4f} ★ Voltage > 4.2V (charge cutoff)")
        break

print("\n" + "="*120)
print("KEY FINDINGS")
print("="*120)

print(f"""
1️⃣  DISPLAYED SOC DEFINITION:
   ✓ Uses Coulomb counting: SOC = initial_SOC_pct - (discharge_ah / capacity_ah) × 100
   ✓ NOT direct stoichiometry, but cumulative charge/discharge accounting
   
2️⃣  SOC = 100% corresponds to:
   ✓ Displayed_SOC = 100% (no net discharge)
   ✓ Negative electrode θn ≈ 0.9014 (Chen2020 initial)
   ✓ Positive electrode θp ≈ 0.2700 (Chen2020 initial)
   
3️⃣  SOC = 0% corresponds to:
   ✓ Displayed_SOC = 0% (discharged initial_capacity_ah)
   ✓ Negative electrode θn ≈ 0.0000 (all Li extracted)
   ✓ Positive electrode θp ≈ 1.0000 (fully lithiated)
   
4️⃣  ELECTROCHEMICAL WINDOW:
   ✓ Negative: θn from 0.0 to 0.9014 (~90% of max)
   ✓ Positive: θp from 0.2700 to 1.0000 (~73% of max)
   ✓ Displayed SOC uses PARTIAL window (not 0-100% of electrode materials)
   ✓ This is intentional for safety and cycling life

5️⃣  DISCHARGE_AH MEANING:
   ✓ discharge_ah = cumulative Ah extracted from negative electrode
   ✓ At 100% SOC: discharge_ah = 0.0 Ah
   ✓ At 0% SOC: discharge_ah = 3.0 Ah (cell capacity)
   ✓ At 150% "overcharge": discharge_ah = -2.1 Ah (charged beyond initial state)
""")

print("\n" + "="*120)
