#!/usr/bin/env python3
"""
Quick test of per-cell CV limiting without external dependencies.
Tests the new _calculate_per_cell_cv_currents() function.
"""

import sys
sys.path.insert(0, '/home/dahong/work/pathsim_playground')

# Import just the CV functions (avoiding pathsim dependency)
import importlib.util
spec = importlib.util.spec_from_file_location("sim_engine", "/home/dahong/work/pathsim_playground/simulation_engine.py")
sim_engine = importlib.util.module_from_spec(spec)

# Load only the module (contains the functions)
try:
    spec.loader.exec_module(sim_engine)
    print("✓ simulation_engine.py loaded successfully")
except ImportError as e:
    print(f"✗ Import error: {e}")
    sys.exit(1)

# Test per-cell CV current function
print("\n" + "="*70)
print("Testing per-cell CV current limiting")
print("="*70)

# Test Case 1: Both cells below 4.16V (normal CC/CV)
print("\nTest 1: Both cells below limit (va=4.10V, vb=4.12V)")
ia_nom, ib_nom = 1.0, 0.8
ia, ib = sim_engine._calculate_per_cell_cv_currents(4.10, 4.12, ia_nom, ib_nom)
print(f"  Nominal: ia={ia_nom}A, ib={ib_nom}A")
print(f"  Adjusted: ia={ia:.3f}A, ib={ib:.3f}A")
print(f"  Status: {'✓ PASS' if ia==ia_nom and ib==ib_nom else '✗ FAIL'} (should be unchanged)")

# Test Case 2: Cell A reaches 4.16V (should reduce ia)
print("\nTest 2: Cell A at limit (va=4.160V, vb=4.10V)")
ia, ib = sim_engine._calculate_per_cell_cv_currents(4.160, 4.10, ia_nom, ib_nom)
print(f"  Nominal: ia={ia_nom}A, ib={ib_nom}A")
print(f"  Adjusted: ia={ia:.3f}A, ib={ib:.3f}A")
print(f"  Status: {'✓ PASS' if ia<ia_nom and ib==ib_nom else '✗ FAIL'} (ia should reduce, ib unchanged)")

# Test Case 3: Cell A at 4.16V + margin (50mV) (should be 0A)
print("\nTest 3: Cell A exceeds limit by margin (va=4.210V, vb=4.10V)")
ia, ib = sim_engine._calculate_per_cell_cv_currents(4.210, 4.10, ia_nom, ib_nom)
print(f"  Nominal: ia={ia_nom}A, ib={ib_nom}A")
print(f"  Adjusted: ia={ia:.3f}A, ib={ib:.3f}A")
print(f"  Status: {'✓ PASS' if ia<0.01 and ib==ib_nom else '✗ FAIL'} (ia should be ~0A, ib unchanged)")

# Test Case 4: Cell B exceeds (asymmetric pack)
print("\nTest 4: Cell B exceeds (va=4.10V, vb=4.175V)")
ia, ib = sim_engine._calculate_per_cell_cv_currents(4.10, 4.175, ia_nom, ib_nom)
print(f"  Nominal: ia={ia_nom}A, ib={ib_nom}A")
print(f"  Adjusted: ia={ia:.3f}A, ib={ib:.3f}A")
print(f"  Status: {'✓ PASS' if ia==ia_nom and ib<ib_nom else '✗ FAIL'} (ia unchanged, ib should reduce)")

# Test Case 5: Both cells exceed (both limited)
print("\nTest 5: Both cells exceed (va=4.16V, vb=4.17V)")
ia, ib = sim_engine._calculate_per_cell_cv_currents(4.16, 4.17, ia_nom, ib_nom)
print(f"  Nominal: ia={ia_nom}A, ib={ib_nom}A")
print(f"  Adjusted: ia={ia:.3f}A, ib={ib:.3f}A")
print(f"  Status: {'✓ PASS' if ia<ia_nom and ib<ib_nom else '✗ FAIL'} (both should reduce)")

# Show reduction curve
print("\n" + "="*70)
print("Per-cell current reduction curve (v_limit=4.16V, margin=0.05V)")
print("="*70)
print("Cell Voltage | Reduction Factor | Current (nominal=1.0A)")
print("-" * 60)
for v in [4.140, 4.150, 4.160, 4.170, 4.180, 4.190, 4.200, 4.210, 4.220]:
    ia_adjusted, _ = sim_engine._calculate_per_cell_cv_currents(v, 0.0, 1.0, 1.0)
    reduction = (1.0 - ia_adjusted) * 100
    print(f"{v:.3f}V     | {reduction:5.1f}%        | {ia_adjusted:.3f}A")

print("\n✓ Per-cell CV limiting test complete!")
