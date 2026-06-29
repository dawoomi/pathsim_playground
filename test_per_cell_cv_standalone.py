#!/usr/bin/env python3
"""
Test per-cell CV limiting logic without pathsim dependency.
Directly tests the proportional control algorithm.
"""

# Replicate the function from simulation_engine.py to test logic
_CHARGE_VOLTAGE_PER_CELL_LIMIT_V = 4.16
_CHARGE_CV_PER_CELL_MARGIN_V = 0.05

def _calculate_per_cell_cv_currents(
    va: float,
    vb: float,
    ia_nominal: float,
    ib_nominal: float,
    v_limit: float = _CHARGE_VOLTAGE_PER_CELL_LIMIT_V,
) -> tuple[float, float]:
    """
    Apply per-cell voltage limiting during CV charging.
    
    When a cell exceeds v_limit, reduce its current proportionally.
    Proportional feedback margin: _CHARGE_CV_PER_CELL_MARGIN_V (50mV)
    """
    ia_adjusted = ia_nominal
    ib_adjusted = ib_nominal
    margin = _CHARGE_CV_PER_CELL_MARGIN_V
    
    # Per-cell feedback: reduce current if cell exceeds limit
    if va > v_limit:
        over_voltage = va - v_limit
        if margin > 0:
            reduction_factor = max(0.0, 1.0 - (over_voltage / margin))
        else:
            reduction_factor = 0.0 if over_voltage > 0 else 1.0
        ia_adjusted = ia_nominal * reduction_factor
    
    if vb > v_limit:
        over_voltage = vb - v_limit
        if margin > 0:
            reduction_factor = max(0.0, 1.0 - (over_voltage / margin))
        else:
            reduction_factor = 0.0 if over_voltage > 0 else 1.0
        ib_adjusted = ib_nominal * reduction_factor
    
    return ia_adjusted, ib_adjusted


print("\n" + "="*70)
print("Testing per-cell CV current limiting")
print("="*70)

# Test Case 1: Both cells below 4.16V (normal CC/CV)
print("\nTest 1: Both cells below limit (va=4.10V, vb=4.12V)")
ia_nom, ib_nom = 1.0, 0.8
ia, ib = _calculate_per_cell_cv_currents(4.10, 4.12, ia_nom, ib_nom)
print(f"  Nominal: ia={ia_nom}A, ib={ib_nom}A")
print(f"  Adjusted: ia={ia:.3f}A, ib={ib:.3f}A")
status1 = "✓ PASS" if ia==ia_nom and ib==ib_nom else "✗ FAIL"
print(f"  Status: {status1} (should be unchanged)")

# Test Case 2: Cell A reaches 4.16V (should reduce ia)
print("\nTest 2: Cell A at limit (va=4.160V, vb=4.10V)")
ia, ib = _calculate_per_cell_cv_currents(4.160, 4.10, ia_nom, ib_nom)
print(f"  Nominal: ia={ia_nom}A, ib={ib_nom}A")
print(f"  Adjusted: ia={ia:.3f}A, ib={ib:.3f}A")
status2 = "✓ PASS" if abs(ia-ia_nom)<0.01 and ib==ib_nom else "✗ FAIL"
print(f"  Status: {status2} (ia should start reducing, ib unchanged)")

# Test Case 3: Cell A at 4.16V + margin (50mV) (should be 0A)
print("\nTest 3: Cell A exceeds limit by margin (va=4.210V, vb=4.10V)")
ia, ib = _calculate_per_cell_cv_currents(4.210, 4.10, ia_nom, ib_nom)
print(f"  Nominal: ia={ia_nom}A, ib={ib_nom}A")
print(f"  Adjusted: ia={ia:.3f}A, ib={ib:.3f}A")
status3 = "✓ PASS" if ia<0.01 and ib==ib_nom else "✗ FAIL"
print(f"  Status: {status3} (ia should be ~0A, ib unchanged)")

# Test Case 4: Cell B exceeds (asymmetric pack)
print("\nTest 4: Cell B exceeds (va=4.10V, vb=4.175V)")
ia, ib = _calculate_per_cell_cv_currents(4.10, 4.175, ia_nom, ib_nom)
print(f"  Nominal: ia={ia_nom}A, ib={ib_nom}A")
print(f"  Adjusted: ia={ia:.3f}A, ib={ib:.3f}A")
status4 = "✓ PASS" if ia==ia_nom and ib<ib_nom else "✗ FAIL"
print(f"  Status: {status4} (ia unchanged, ib should reduce)")

# Test Case 5: Both cells exceed (both limited)
print("\nTest 5: Both cells exceed (va=4.165V, vb=4.175V)")
ia, ib = _calculate_per_cell_cv_currents(4.165, 4.175, ia_nom, ib_nom)
print(f"  Nominal: ia={ia_nom}A, ib={ib_nom}A")
print(f"  Adjusted: ia={ia:.3f}A, ib={ib:.3f}A")
status5 = "✓ PASS" if ia<ia_nom and ib<ib_nom else "✗ FAIL"
print(f"  Status: {status5} (both should reduce)")

# Show reduction curve
print("\n" + "="*70)
print("Per-cell current reduction curve (v_limit=4.16V, margin=0.05V)")
print("="*70)
print("Cell Voltage | Reduction Factor | Current (nominal=1.0A)")
print("-" * 60)
for v in [4.140, 4.150, 4.160, 4.170, 4.180, 4.190, 4.200, 4.210, 4.220]:
    ia_adjusted, _ = _calculate_per_cell_cv_currents(v, 0.0, 1.0, 1.0)
    reduction = (1.0 - ia_adjusted) * 100
    print(f"{v:.3f}V     | {reduction:5.1f}%        | {ia_adjusted:.3f}A")

# Summary
print("\n" + "="*70)
all_pass = all([s.startswith("✓") for s in [status1, status2, status3, status4, status5]])
if all_pass:
    print("✓ All tests PASSED!")
else:
    print("✗ Some tests FAILED - check implementation")
print("="*70)
