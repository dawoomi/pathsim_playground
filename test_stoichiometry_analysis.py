#!/usr/bin/env python3
"""
Detailed stoichiometry analysis:
- Extract DFN discharge_ah, voltage, negative/positive electrode stoichiometry
- Map to displayed SOC
- Verify SOC window coverage
"""

import sys
sys.path.insert(0, '/home/dahong/work/pathsim_playground')

from pybamm_cell_model import PyBaMMCellModel
import pybamm

print("\n" + "="*100)
print("SOC DEFINITION & STOICHIOMETRY ANALYSIS")
print("="*100)

# Create cell at different SOC levels
test_socs = [0.0, 10.0, 25.0, 50.0, 75.0, 90.0, 100.0]

print("\n" + "="*100)
print("PART 1: SOC DEFINITION (How is displayed SOC calculated?)")
print("="*100)

# Check pybamm_cell_model.py source
with open('/home/dahong/work/pathsim_playground/pybamm_cell_model.py', 'r') as f:
    content = f.read()
    
# Find SOC extraction method
import re
soc_match = re.search(r'def _extract_soc.*?\n(.*?)\n    def', content, re.DOTALL)
if soc_match:
    print("\n📋 Current SOC Extraction Method (from pybamm_cell_model.py):")
    print("-" * 100)
    lines = soc_match.group(0).split('\n')[:15]
    for line in lines:
        print(line)

print("\n" + "="*100)
print("PART 2: DFN INTERNAL STATE AT DIFFERENT SOC LEVELS")
print("="*100)

# Create a fresh cell and probe at different states
cell = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=100.0, parameter_set="Chen2020")

print("\n\nScanning stoichiometry from 100% to 0% via discharge:\n")

# Print header
print(f"{'Time[s]':<12} {'SOC[%]':<12} {'V_terminal[V]':<15} {'Disch_Ah[Ah]':<15} {'θn[-]':<12} {'θp[-]':<12}")
print("-" * 95)

# Simulate discharge to capture stoichiometry evolution
dt = 30.0
discharge_current = 3.0  # 1C discharge
max_steps = 3000

for step in range(max_steps):
    # Get current state
    v = cell.get_voltage()
    soc = cell.get_soc()
    
    # Try to extract discharge_ah and stoichiometry from solution
    try:
        solution = cell._pybamm_solution
        
        # Get discharge_ah
        if "Discharge capacity [A.h]" in solution:
            dah = solution["Discharge capacity [A.h]"].entries[-1]
        else:
            dah = float('nan')
        
        # Get stoichiometries
        # θn = c_n / c_n_max (negative electrode)
        # θp = c_p / c_p_max (positive electrode)
        
        theta_n = None
        theta_p = None
        
        # Try to find stoichiometry variables
        try:
            if "Negative electrode stoichiometry" in solution:
                theta_n = solution["Negative electrode stoichiometry"].entries[-1]
        except:
            pass
        
        try:
            if "Positive electrode stoichiometry" in solution:
                theta_p = solution["Positive electrode stoichiometry"].entries[-1]
        except:
            pass
        
        # If stoichiometry not found, try computing from electrolyte
        if theta_n is None or theta_p is None:
            try:
                # Alternative: look for concentration profiles
                conc_n = None
                conc_p = None
                for key in solution.keys():
                    if "negative" in key.lower() and "concentration" in key.lower():
                        conc_n = solution[key]
                    if "positive" in key.lower() and "concentration" in key.lower():
                        conc_p = solution[key]
                
            except:
                pass
        
        # Print data
        print(f"{step*dt:<12.0f} {soc:<12.2f} {v:<15.4f} {dah:<15.6f} {str(theta_n):<12} {str(theta_p):<12}")
        
    except Exception as e:
        print(f"{step*dt:<12.0f} {soc:<12.2f} {v:<15.4f} {'N/A':<15} {'ERR':<12} {'ERR':<12}")
    
    # Take one discharge step
    cell.update(current=-discharge_current, dt=dt)
    
    # Stop when voltage drops below 2.5V
    if v < 2.5:
        print(f"\n✓ Discharge complete at V={v:.3f}V")
        break

print("\n" + "="*100)
print("PART 3: EXTRACTING STOICHIOMETRY FROM PYBAMM SOLUTION")
print("="*100)

# Create fresh cell and inspect solution structure
cell2 = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=100.0, parameter_set="Chen2020")

print("\nAvailable keys in PyBaMM solution at 100% SOC:")
print("-" * 100)

try:
    sol = cell2._pybamm_solution
    
    # Get all available variables
    all_keys = sol.keys()
    
    # Filter for stoichiometry-related
    stoich_keys = [k for k in all_keys if 'stoich' in k.lower()]
    conc_keys = [k for k in all_keys if 'concentration' in k.lower()]
    capacity_keys = [k for k in all_keys if 'capacity' in k.lower() or 'discharge' in k.lower()]
    
    print(f"\nStoichiometry variables ({len(stoich_keys)}):")
    for k in stoich_keys[:10]:
        try:
            val = sol[k].entries[-1]
            print(f"  • {k}: {val:.6f}")
        except:
            print(f"  • {k}: <extraction failed>")
    
    print(f"\nConcentration variables ({len(conc_keys)}):")
    for k in conc_keys[:10]:
        print(f"  • {k}")
    
    print(f"\nCapacity/Discharge variables ({len(capacity_keys)}):")
    for k in capacity_keys:
        try:
            val = sol[k].entries[-1]
            print(f"  • {k}: {val:.6f}")
        except:
            print(f"  • {k}: <extraction failed>")
    
    print(f"\nOther key variables (first 20):")
    other_keys = [k for k in all_keys if k not in stoich_keys + conc_keys + capacity_keys]
    for k in other_keys[:20]:
        print(f"  • {k}")
        
except Exception as e:
    print(f"Error accessing solution: {e}")

print("\n" + "="*100)
print("PART 4: CURRENT SOC CALCULATION")
print("="*100)

print("""
SOC Formula (from simulation_engine.py):

    SOC = initial_SOC_pct - (discharge_ah / capacity_ah) × 100

Where:
  - initial_SOC_pct: Starting SOC percentage (nominally 100%)
  - discharge_ah: Total Ah discharged (from PyBaMM solution["Discharge capacity [A.h]"])
  - capacity_ah: Battery capacity (3.0 Ah for Cell A)

Example:
  At 100% SOC: discharge_ah = 0 Ah → SOC = 100% - 0% = 100%
  At 50% SOC:  discharge_ah = 1.5 Ah → SOC = 100% - (1.5/3.0)×100 = 50%
  At 0% SOC:   discharge_ah = 3.0 Ah → SOC = 100% - (3.0/3.0)×100 = 0%

❓ QUESTION: Does this window match DFN's electrochemical window?
""")

print("\n" + "="*100)
