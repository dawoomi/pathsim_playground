#!/usr/bin/env python3
"""
Check initial state and CV termination condition
"""

import sys
sys.path.insert(0, '/home/dahong/work/pathsim_playground')

from pybamm_cell_model import PyBaMMCellModel

# Create fresh DFN cell at 100% SOC
cell_a = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=100.0, parameter_set="Chen2020")

print("\n" + "="*80)
print("INITIAL STATE CHECK (100% SOC)")
print("="*80)

va_init = cell_a.get_voltage()
soc_a_init = cell_a.get_soc()

print(f"\nFresh DFN Cell @ 100% SOC:")
print(f"  Voltage:           {va_init:.3f} V")
print(f"  SOC:               {soc_a_init:.2f}%")
print(f"\n  Expected @ 100% SOC: ~4.2V (Li-ion standard)")
print(f"  Actual:             {va_init:.3f}V")

if va_init < 4.1:
    print(f"  ⚠ Issue: Voltage too low for 100% SOC!")
    print(f"     Difference: {4.2 - va_init:.3f}V below 4.2V")
else:
    print(f"  ✓ Voltage reasonable")

print("\n" + "="*80)
print("CV TERMINATION CONDITION CHECK")
print("="*80)

print(f"\nFrom simulation_engine.py:")
print(f"  _CHARGE_CV_CURRENT_THRESHOLD_A_FRACTION = 0.05")
print(f"\nFor different capacities:")
print(f"  3.0 Ah cell: 5% × 3.0A = 0.15 A threshold")
print(f"  2.7 Ah cell: 5% × 3.0A = 0.15 A threshold (Pack 1C)")
print(f"\nIn the simulation:")
print(f"  Pack current = 3.0A")
print(f"  0.05C threshold = 0.15A")
print(f"  At end of Cycle 2:")
print(f"    I_A = -0.150A")
print(f"    I_B = -0.149A")
print(f"  ⚠ This is EXACTLY at the threshold!")
print(f"     So CV is held until I drops below 0.15A AND duration > 120s")
print(f"\n  Duration check:")
print(f"    CV duration = 7950s / 120s per minute = 6.625 minutes")
print(f"    ✓ Duration > 120s satisfied")
print(f"\n  But CV is terminating at ~0.15A (the threshold)")
print(f"  This means CV phase ends when current reaches limit")
print(f"  Then CV continues because I still = 0.15A")
print(f"\n  PROBLEM: CV termination requires I_avg < 0.05C for 120s")
print(f"           But current is stuck at 0.05C, so it never drops below")
print(f"           This causes CV to extend indefinitely until SOC bound hit")

print("\n" + "="*80)
print("SOC/VOLTAGE MAPPING ISSUE")
print("="*80)

# Try different SOC values
print("\nVoltage vs SOC in Chen2020 DFN:")
test_socs = [0, 20, 40, 60, 80, 90, 95, 100]

for test_soc in test_socs:
    test_cell = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=test_soc, parameter_set="Chen2020")
    v_test = test_cell.get_voltage()
    print(f"  SOC {test_soc:3d}%: {v_test:.3f} V")

print("\nExpected Li-ion profile:")
print("  SOC   0%:  3.0V")
print("  SOC  50%:  3.6V") 
print("  SOC  80%:  4.0V")
print("  SOC  95%:  4.15V")
print("  SOC 100%:  4.2V")

print("\n" + "="*80)
