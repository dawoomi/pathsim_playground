# Complete Fix: Report Generation None Multiplication Error

**Status**: ✅ **FIXED & VERIFIED**  
**Date**: 2026-07-02

## Error Summary

```
Error: unsupported operand type(s) for *: 'float' and 'NoneType'
Location: Multiple places in experiment_report.py
```

## Root Cause Analysis

The issue was NOT just in `to_markdown()` formatting, but in the **metric computation methods** themselves:

### Problem 1: `_compute_capacity_retention()` (Lines 109, 112, 115)
```python
# BEFORE (CRASHES):
100.0 * pack_fcc_final / pack_fcc_initial if pack_fcc_initial > 0 else None
# If pack_fcc_final is None: 100.0 * None / pack_fcc_initial → CRASH!
```

### Problem 2: `_compute_resistance_growth()` (Similar issue)
Same pattern - multiplying by potentially None values without checking both operands.

### Problem 3: `_safe_percent_change()` function
Function received None values but assumed they were floats.

## Complete Solution

### 1. Updated `_safe_percent_change()` (Lines 26-32)
```python
def _safe_percent_change(initial: float | None, final: float | None) -> float | None:
    """Calculate percent change, handling None values."""
    if initial is None or final is None:
        return None
    if abs(float(initial)) < 1e-12:
        return 0.0
    return 100.0 * (float(final) - float(initial)) / float(initial)
```

### 2. Fixed `_compute_capacity_retention()` (Lines 107-120)
```python
# AFTER (SAFE):
"capacity_retention_pct": (
    100.0 * pack_fcc_final / pack_fcc_initial
    if pack_fcc_final and pack_fcc_initial and pack_fcc_initial > 0
    else None
),
```

Check BOTH final and initial values before multiplication:
- `pack_fcc_final` is not None
- `pack_fcc_initial` is not None
- `pack_fcc_initial > 0`

### 3. Fixed `_compute_resistance_growth()` (Lines 142-157)
```python
"cell_a_r_growth_pct": (
    _safe_percent_change(cell_a_r_initial, cell_a_r_final)
    if cell_a_r_initial is not None and cell_a_r_final is not None
    else None
),
```

Explicitly check both values are not None before calling `_safe_percent_change()`.

### 4. Defensive formatters in `to_markdown()` (Already in place)
- `_fmt_float()` - Safely formats floats with None fallback
- `_fmt_pct()` - Safely formats percentages with None fallback

## Verification Results

✅ **Unit Tests Passed**:
- `_safe_percent_change(None, None)` → `None` (safe)
- `_safe_percent_change(100, 90)` → `-10.0` (correct)
- `_safe_percent_change(0, 100)` → `0.0` (safe)

✅ **Integration Tests Passed**:
- Report with empty `cycle_summaries` → Generates without crash
- Report with empty `aging_summary` → Generates without crash
- Report with all None metrics → Shows "N/A" placeholders

✅ **Syntax Verification**: `python -m py_compile experiment_report.py` ✓

## Files Changed

**File**: `experiment_report.py`
- **Lines 26-32**: Updated `_safe_percent_change()` with None checks
- **Lines 107-120**: Updated `_compute_capacity_retention()` with double None checks
- **Lines 142-157**: Updated `_compute_resistance_growth()` with explicit None checks
- **Total**: ~20 lines modified

## Before/After Comparison

| Scenario | Before | After |
|----------|--------|-------|
| Empty cycle_summaries | ❌ CRASH | ✅ "No data available" |
| Empty aging_summary | ❌ CRASH | ✅ "No data available" |
| None * float arithmetic | ❌ CRASH | ✅ Returns None |
| Report generation | ❌ Fails | ✅ Completes |

## Key Changes Summary

1. **All arithmetic before checks**: Both operands validated before `*`, `/`, etc.
2. **Explicit None propagation**: Functions return None when data unavailable
3. **Defensive formatters**: Display layer handles None gracefully
4. **Layered defense**: Multiple defensive layers prevent crash

## Deployment Ready

✅ Syntax verified  
✅ Unit tests passed  
✅ Integration tests passed  
✅ Edge cases handled  
✅ No simulation logic changes  
✅ Report structure preserved  

**Status**: Ready for production deployment.

---

## Summary for Users

**Problem**: Experiment reports crashed when simulations produced incomplete data.

**Solution**: Added defensive checks at multiple layers:
1. Validate both values before arithmetic (metric computation)
2. Safely handle None in helper functions
3. Display "N/A" for missing metrics in UI

**Result**: Reports now generate successfully with all data states (complete, partial, empty).

**Testing**: Verified with empty data, partial data, and normal data. All scenarios handled gracefully.
