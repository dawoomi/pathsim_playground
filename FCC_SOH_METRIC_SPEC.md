# FCC / SOH Metric Specification

- Date: 2026-06-30
- Scope: Battery-aging observability
- Status: Design specification only
- Non-goals: No implementation, no charger architecture change, no PI-style CV work, no Step Charge work

## 1. Purpose
This document defines the simulator metrics for physics-based aging studies.

The goal is to separate:
- legacy fixed-capacity observability metrics,
- primary health metrics for study reporting,
- power-health metrics,
- diagnostic degradation metrics.

## 2. Legacy Metrics
These metrics are retained only for backward compatibility and pipeline continuity.
They are not the recommended physics-based aging metrics.

### 2.1 FCC_fixed_capacity
Definition:
- Full charge capacity inferred from cycle SOC window using fixed nominal capacity.

Conceptually:
- throughput_Ah is computed from SOC change and fixed capacity_ah
- FCC is then reconstructed from that same fixed-capacity SOC window

Interpretation:
- Stable observability metric
- Useful for smoke testing and artifact validation
- Not valid as a degradation-sensitive FCC definition

### 2.2 SOH_fixed_capacity
Definition:
- SOH derived from FCC_fixed_capacity divided by fixed beginning-of-life nominal capacity.

Interpretation:
- Legacy compatibility metric only
- Not appropriate for physics-based aging studies

## 3. Primary Metrics
These are the recommended simulator health metrics for aging-study reporting.

### 3.1 FCC_ah
Definition:
- Deliverable discharge capacity [Ah] from the current degraded cell or pack state under a fixed reference discharge protocol.

This is the primary FCC definition.

Recommended interpretation:
- The most physically meaningful measure of usable capacity remaining
- Includes the combined effect of LLI, LAM, SEI-related loss, and other degradation-induced state shifts

### 3.2 FCC_BOL_ah
Definition:
- Beginning-of-life reference FCC [Ah] measured using the same reference discharge protocol as FCC_ah.

Rule:
- FCC_BOL_ah must be established once per cell or pack configuration
- FCC_BOL_ah must use the same:
  - discharge current
  - cutoff rule
  - charge start condition
  - model and parameter set

### 3.3 SOH_capacity_pct
Definition:

$$
SOH_{capacity, pct} = \frac{FCC_{ah}}{FCC_{BOL, ah}} \times 100
$$

Interpretation:
- Primary health metric for aging-study reporting
- Represents remaining usable capacity relative to BOL

## 4. Power Metrics
These metrics capture rate capability and resistance-related performance degradation.
They must be reported separately from capacity health.

### 4.1 Resistance_ohm
Definition:
- Effective resistance indicator reported by the physics model or chosen resistance summary extraction method.

Interpretation:
- Diagnostic or secondary performance metric
- Not a substitute for FCC_ah

### 4.2 Resistance_growth_pct
Definition:

$$
Resistance\_growth_{pct} = \left(\frac{Resistance_{ohm}}{Resistance_{BOL, ohm}} - 1\right) \times 100
$$

Interpretation:
- Direct indicator of resistance increase versus BOL
- Useful for power fade and thermal penalty analysis

### 4.3 SOH_power_pct
Definition:

$$
SOH_{power, pct} = \frac{Resistance_{BOL, ohm}}{Resistance_{ohm}} \times 100
$$

Interpretation:
- Secondary health metric for power capability
- Must not replace SOH_capacity_pct

## 5. Diagnostic Metrics
These metrics are used for degradation attribution and mechanism analysis.
They explain why FCC_ah and SOH_capacity_pct changed.
They are not the primary health definition.

### 5.1 LLI_pct
Definition:
- Loss of lithium inventory [%] from PyBaMM degradation state variables.

Interpretation:
- Capacity-loss driver
- Useful for identifying lithium-loss-dominated aging

### 5.2 LAM_neg_pct
Definition:
- Loss of active material in the negative electrode [%].

Interpretation:
- Negative-electrode degradation attribution metric

### 5.3 LAM_pos_pct
Definition:
- Loss of active material in the positive electrode [%].

Interpretation:
- Positive-electrode degradation attribution metric

### 5.4 SEI_capacity_loss_ah
Definition:
- Capacity loss [Ah] attributed to SEI-related side reaction consumption, based on available PyBaMM output variables.

Interpretation:
- Diagnostic attribution metric
- Must not be double-counted inside FCC if FCC is already measured by reference discharge

## 6. FCC Reference Discharge Protocol
FCC_ah and FCC_BOL_ah must be measured using a fixed protocol.
Protocol consistency is mandatory.

### 6.1 Discharge Current
Recommended rule:
- Use one fixed reference discharge current per study configuration
- The same current must be used for both FCC_BOL_ah and FCC_ah

Specification field:
- `fcc_reference_discharge_current_a`

Recommended design choice:
- Use a moderate current representative of the simulator's intended study regime
- Avoid changing current across cycles if the goal is health trending

### 6.2 Cutoff Rule
Recommended rule:
- FCC discharge ends at a fixed cutoff condition

Primary recommended cutoff:
- terminal voltage cutoff

Specification field:
- `fcc_reference_cutoff_voltage_v`

Alternative allowed rule:
- a model-consistent lower SOC bound, if voltage cutoff is not suitable for the chosen study setup

Constraint:
- The cutoff rule must be identical for FCC_BOL_ah and FCC_ah

### 6.3 BOL Baseline Rule
Definition:
- FCC_BOL_ah is measured once from the undegraded beginning-of-life state using the exact same discharge protocol.

Required invariants:
- same model class
- same chemistry / parameter set
- same discharge current
- same cutoff rule
- same temperature assumptions
- same pack/cell topology used for comparison target

Recommended storage:
- FCC_BOL_ah should be stored explicitly in per-study metadata
- It must not be re-inferred from later degraded cycles

## 7. Recommended Reporting Structure
### 7.1 Primary Metrics
- FCC_ah
- FCC_BOL_ah
- SOH_capacity_pct

### 7.2 Power Metrics
- Resistance_ohm
- Resistance_growth_pct
- SOH_power_pct

### 7.3 Diagnostic Metrics
- LLI_pct
- LAM_neg_pct
- LAM_pos_pct
- SEI_capacity_loss_ah

## 8. Metric Roles
### 8.1 Primary study outcome metrics
- FCC_ah
- SOH_capacity_pct

### 8.2 Secondary performance metrics
- Resistance_ohm
- Resistance_growth_pct
- SOH_power_pct

### 8.3 Mechanism attribution metrics
- LLI_pct
- LAM_neg_pct
- LAM_pos_pct
- SEI_capacity_loss_ah

## 9. Summary of Recommended Position
- Keep FCC_fixed_capacity and SOH_fixed_capacity only as legacy compatibility metrics.
- Use FCC_ah as the primary physics-based FCC definition.
- Use SOH_capacity_pct as the primary health metric.
- Report resistance-based metrics separately as power-health indicators.
- Report LLI, LAM, and SEI metrics as diagnostic degradation indicators.
