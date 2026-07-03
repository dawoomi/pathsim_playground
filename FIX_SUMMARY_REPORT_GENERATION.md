# Quick Reference: Report Generation Fix

## Problem
```
Error: unsupported operand type(s) for *: 'float' and 'NoneType'
Location: experiment_report.py to_markdown() method
Trigger: Attempting multiplication or format on None values
```

## Root Cause
When simulation produces empty `cycle_summaries` or `aging_summary`, computed metrics return None. The markdown generator attempted:
- Arithmetic: `None * 100`
- Formatting: `f"{None:.1f}"`

## Solution

### Added Defensive Formatters (lines 32-53)
```python
def _fmt_float(value: float | None, fmt: str = ".1f", default: str = "N/A") -> str:
    """Safely format float value, returning default string if None."""
    if value is None:
        return default
    try:
        return f"{value:{fmt}}"
    except (TypeError, ValueError):
        return default

def _fmt_pct(value: float | None, fmt: str = ".1f", default: str = "N/A") -> str:
    """Safely format percentage value, returning default string if None."""
    if value is None:
        return default
    try:
        return f"{value:{fmt}}%"
    except (TypeError, ValueError):
        return default
```

### Updated 4 Sections of to_markdown()

| Section | Lines | Change |
|---------|-------|--------|
| Configuration | 323-330 | Use `_fmt_float()` and safe multiplication for taper current |
| Runtime Statistics | 338-340 | Use `_fmt_float()` for wall time |
| Capacity Retention | 343-357 | Safe formatting of all retention metrics |
| Resistance Growth | 359-380 | Safe formatting of resistance values |

## Test Results

```
✅ Empty cycle_summaries handled
✅ Empty aging_summary handled
✅ Partial data handled (one cell vs two)
✅ All None values show "N/A"
✅ Missing sections show appropriate messages
✅ Report structure preserved
```

## Before/After Examples

### Before (CRASHES)
```python
f"| CV Taper Current | {cfg['cv_taper_current_threshold_a_fraction']*100:.1f}% C |"
# TypeError: unsupported operand type(s) for *: 'float' and 'NoneType'
```

### After (SAFE)
```python
taper_pct = _fmt_pct(
    cfg['cv_taper_current_threshold_a_fraction'] * 100
    if cfg['cv_taper_current_threshold_a_fraction'] is not None
    else None,
    ".1f"
)
lines.append(f"| CV Taper Current | {taper_pct} C |")
# Output: "| CV Taper Current | N/A C |" (or actual value if available)
```

## Files Changed
- [experiment_report.py](experiment_report.py): ~25 lines (2 new functions, 4 updated sections)

## Verification
✅ `python -m py_compile experiment_report.py` — syntax OK
✅ Unit test: Defensive formatters work with None and valid values
✅ Integration test: Report generation succeeds with empty data

## Deployment Status
✅ Ready for next simulation run

## No Changes To
- Simulation logic
- Data collection
- Report structure
- Status determination algorithm

---

**See also**: 
- Full investigation: [INVESTIGATION_REPORT_GENERATION_FAILURE.md](INVESTIGATION_REPORT_GENERATION_FAILURE.md)
- Design context: [STRATEGIC_TRANSITION_AGING_RESEARCH_PLATFORM.md](STRATEGIC_TRANSITION_AGING_RESEARCH_PLATFORM.md)
