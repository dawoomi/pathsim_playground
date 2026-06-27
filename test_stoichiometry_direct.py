#!/usr/bin/env python3
"""
Stoichiometry analysis using PyBaMM directly
- Access Chen2020 parameter set
- Extract electrode stoichiometry limits
- Map to SOC window
"""

import pybamm
import numpy as np

print("\n" + "="*100)
print("STOICHIOMETRY & SOC WINDOW ANALYSIS (PART 1: PARAMETER LIMITS)")
print("="*100)

# Load Chen2020 parameter set
param = pybamm.ParameterValues("Chen2020")

print("\n1️⃣  ACTIVE MATERIAL PROPERTIES:")
print("-" * 100)

# Get electrode properties
try:
    c_n_max = param["Maximum concentration in negative electrode [mol.m-3]"]
    c_p_max = param["Maximum concentration in positive electrode [mol.m-3]"]
    
    print(f"  Negative electrode max concentration (c_n_max): {c_n_max:.2e} mol/m³")
    print(f"  Positive electrode max concentration (c_p_max): {c_p_max:.2e} mol/m³")
except Exception as e:
    print(f"  Error: {e}")

print("\n2️⃣  STOICHIOMETRY LIMITS (θ = c/c_max):")
print("-" * 100)

try:
    # Initial stoichiometries
    theta_n_init = param["Initial concentration in negative electrode [mol.m-3]"] / c_n_max
    theta_p_init = param["Initial concentration in positive electrode [mol.m-3]"] / c_p_max
    
    print(f"  At initial state (100% SOC):")
    print(f"    θn (negative) = {theta_n_init:.4f}")
    print(f"    θp (positive) = {theta_p_init:.4f}")
    
    # Try to find min/max stoichiometries
    # These are typically model parameters
    theta_n_min = param.get("Minimum concentration in negative electrode [mol.m-3]", None)
    theta_n_max = param.get("Maximum concentration in negative electrode [mol.m-3]", None)
    
except Exception as e:
    print(f"  Error: {e}")

print("\n3️⃣  SOC DEFINITION IN PYBAMM:")
print("-" * 100)

# Chen2020 uses this SOC: SOC = (c_n - c_n_min) / (c_n_max - c_n_min)
# where c_n is average negative electrode concentration

print("""
PyBaMM's SOC (State of Charge) definition:
  
  SOC = (c_n_avg - c_n_min) / (c_n_max - c_n_min)
  
Where:
  - c_n_avg: Current average concentration in negative electrode
  - c_n_min: Minimum stoichiometric concentration (usually 0, at full discharge)
  - c_n_max: Maximum stoichiometric concentration (at full charge)

But our implementation uses:
  
  Displayed_SOC = initial_SOC_pct - (discharge_ah / capacity_ah) × 100
  
This is Coulomb counting based on discharge capacity, NOT direct stoichiometry.

❓ Question: Are these two windows aligned?
""")

print("\n" + "="*100)
print("STOICHIOMETRY ANALYSIS (PART 2: ACTUAL DFN SIMULATION)")
print("="*100)

# Create a cycle: discharge then charge, capturing values
print("\nSimulating discharge cycle to capture stoichiometry evolution:\n")

# Import our models
import sys
sys.path.insert(0, '/home/dahong/work/pathsim_playground')

from pybamm_cell_model import PyBaMMCellModel

# Start at 50% SOC to avoid charge cutoff event
cell = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=50.0, parameter_set="Chen2020")

print(f"{'Time[s]':<10} {'SOC[%]':<10} {'V[V]':<10} {'Disch_Ah[Ah]':<14} {'Solution Keys':<50}")
print("-" * 100)

# Get solution at initial state
sol = cell._solution
keys_list = list(sol.keys())

print(f"{'0':<10} {'50.00':<10} {cell.get_voltage():<10.3f} {'N/A':<14} {len(keys_list)} keys available")

# Show all available keys
print("\n📊 All available PyBaMM solution keys:")
print("-" * 100)

# Categorize keys
stoich_keys = []
conc_keys = []
voltage_keys = []
current_keys = []
capacity_keys = []
other_keys = []

for k in keys_list:
    if 'stoich' in k.lower():
        stoich_keys.append(k)
    elif 'concentration' in k.lower():
        conc_keys.append(k)
    elif 'voltage' in k.lower():
        voltage_keys.append(k)
    elif 'current' in k.lower():
        current_keys.append(k)
    elif 'capacity' in k.lower() or 'discharge' in k.lower():
        capacity_keys.append(k)
    else:
        other_keys.append(k)

print(f"\n✓ Stoichiometry variables ({len(stoich_keys)}):")
for k in stoich_keys:
    print(f"    {k}")

print(f"\n✓ Concentration variables ({len(conc_keys)}):")
for k in conc_keys[:5]:
    print(f"    {k}")
if len(conc_keys) > 5:
    print(f"    ... and {len(conc_keys)-5} more")

print(f"\n✓ Capacity/Discharge variables ({len(capacity_keys)}):")
for k in capacity_keys:
    print(f"    {k}")

print(f"\n✓ Voltage variables ({len(voltage_keys)}):")
for k in voltage_keys:
    print(f"    {k}")

print(f"\n✓ Other variables ({len(other_keys)}):")
for k in other_keys[:10]:
    print(f"    {k}")
if len(other_keys) > 10:
    print(f"    ... and {len(other_keys)-10} more")

print("\n" + "="*100)
print("STOICHIOMETRY VALUES AT 50% SOC:")
print("="*100)

# Extract actual stoichiometry values
print("\nExtracted values from solution:")
try:
    for key in stoich_keys + capacity_keys + voltage_keys:
        try:
            val = sol[key].entries[-1]
            print(f"  {key}: {val:.6f}")
        except:
            print(f"  {key}: <could not extract>")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "="*100)
