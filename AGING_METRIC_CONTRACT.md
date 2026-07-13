# Aging Metric Contract

## Scope

This document defines the meaning and validity status of aging-related metrics emitted by the current diagnostics pipeline.

## Definitions

### Nominal Capacity
- User-configured or profile-configured nameplate cell capacity in ampere-hours.
- Used as a static reference for current FCC/SOH placeholder reporting.
- Not itself a degradation measurement.

### Throughput Capacity
- Cumulative charge/discharge throughput reported by the solved PyBaMM state.
- Used for observability and trend checks.
- Throughput accumulation is not equivalent to physical full-charge capacity fade.

### Degradation Diagnostics
- Directly queried PyBaMM model variables used for observability only.
- Includes LLI, LAM, SEI-related values, resistance proxy values, and selected capacity-related diagnostics.
- These diagnostics are valid only as model outputs under the configured PyBaMM options and coefficients.

### Resistance Proxy
- `Resistance [Ohm]` is treated as a PyBaMM model-derived diagnostic proxy.
- It is not validated experimental DCIR or pack impedance measurement.
- It may still be useful for relative trend observation across cycles.

### Physical FCC Candidate
- A future metric derived from validated degradation-aware capacity definition.
- Must be based on a physically justified and reviewed mapping from model state or measured deliverable capacity.
- Not yet implemented in the current reporting contract.

### Physical SOH
- A future state-of-health metric derived from a validated physical FCC definition.
- Physical SOH is currently unavailable.
- Current reports must not present nominal-derived SOH placeholders as physical degradation SOH.

## Current Reporting Contract

### FCC/SOH Status
- `fcc_estimate_*` fields are nominal-derived placeholders.
- `soh_*` fields are nominal-derived placeholders.
- `fcc_estimate_source` and `soh_estimate_source` must remain explicit in outputs.
- These values are suitable only for wiring validation and output-shape continuity.

### Physical SOH Availability
- `physical_soh_tracking_available` must remain `false` until a validated physical FCC definition exists.
- Reports must clearly state that physical degradation SOH is unavailable.

### Resistance Interpretation
- Resistance trend outputs are model diagnostics, not experimental validation metrics.
- Reports must identify resistance as a model-derived proxy.

## Reporting Rules
- Never describe nominal-derived SOH as physical degradation SOH.
- Never imply that resistance proxy equals measured DCIR.
- Preserve unavailable/null diagnostics rather than silently replacing them with zero.
- Keep trend warnings and continuity checks separate from FCC/SOH placeholder interpretation.
