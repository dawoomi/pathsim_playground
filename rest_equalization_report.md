# Rest-Period Equalization Diagnostic Report

## Source
Trace: `n11_rest_validation_trace.csv` (10-cycle N11 validation run)

Diagnostic only. No simulation model changes.

## Configuration
- 10 full cycles
- Rest after discharge: 1800 s (rest1, 180 × dt=10s)
- Rest after charge: 1800 s (rest2, 180 × dt=10s)
- Voltage hierarchy: target=4.20V, limit=4.25V, cutoff=4.30V
- Pack current: 2.0 A discharge, 5.7 A charge

## rest1 — Post-Discharge Rest (10 segments)

| Cycle | Start [s] | End [s] | ΔV_start [mV] | ΔV_end [mV] | Reduction [mV] | Ia_mean [mA] | Ib_mean [mA] | Ia_peak [mA] | Ib_peak [mA] |
|------:|----------:|--------:|--------------:|------------:|---------------:|-------------:|-------------:|-------------:|-------------:|
| 1 | 6010 | 7800 | +0.0000 | +0.0000 | +0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 2 | 20890 | 22680 | +0.0000 | -0.0000 | -0.0000 | 0.0004 | -0.0004 | 0.0050 | 0.0050 |
| 3 | 35800 | 37590 | -0.0000 | +0.0001 | -0.0001 | -0.0006 | 0.0006 | 0.0077 | 0.0077 |
| 4 | 50710 | 52500 | +0.0000 | -0.0001 | -0.0001 | 0.0007 | -0.0007 | 0.0083 | 0.0083 |
| 5 | 65620 | 67410 | +0.0000 | +0.0000 | -0.0000 | -0.0006 | 0.0006 | 0.0056 | 0.0056 |
| 6 | 80520 | 82310 | +0.0000 | -0.0000 | -0.0000 | 0.0003 | -0.0003 | 0.0053 | 0.0053 |
| 7 | 95420 | 97210 | +0.0000 | +0.0001 | -0.0000 | -0.0001 | 0.0001 | 0.0066 | 0.0066 |
| 8 | 110330 | 112120 | +0.0000 | -0.0000 | -0.0000 | 0.0006 | -0.0006 | 0.0096 | 0.0096 |
| 9 | 125240 | 127030 | +0.0000 | -0.0000 | -0.0000 | 0.0003 | -0.0003 | 0.0037 | 0.0037 |
| 10 | 140150 | 141940 | +0.0000 | -0.0000 | -0.0000 | 0.0002 | -0.0002 | 0.0089 | 0.0089 |

## rest2 — Post-Charge Rest (10 segments)

| Cycle | Start [s] | End [s] | ΔV_start [mV] | ΔV_end [mV] | Reduction [mV] | Ia_mean [mA] | Ib_mean [mA] | Ia_peak [mA] | Ib_peak [mA] |
|------:|----------:|--------:|--------------:|------------:|---------------:|-------------:|-------------:|-------------:|-------------:|
| 1 | 13090 | 14880 | -0.0000 | +0.0000 | -0.0000 | -0.0001 | 0.0001 | 0.0030 | 0.0030 |
| 2 | 28000 | 29790 | -0.0000 | -0.0000 | -0.0000 | 0.0001 | -0.0001 | 0.0048 | 0.0048 |
| 3 | 42910 | 44700 | +0.0000 | +0.0000 | -0.0000 | -0.0000 | 0.0000 | 0.0042 | 0.0042 |
| 4 | 57820 | 59610 | -0.0000 | -0.0000 | +0.0000 | -0.0000 | 0.0000 | 0.0043 | 0.0043 |
| 5 | 72720 | 74510 | +0.0000 | +0.0000 | +0.0000 | 0.0000 | -0.0000 | 0.0039 | 0.0039 |
| 6 | 87620 | 89410 | -0.0000 | +0.0000 | -0.0000 | -0.0003 | 0.0003 | 0.0043 | 0.0043 |
| 7 | 102530 | 104320 | +0.0000 | +0.0000 | -0.0000 | -0.0002 | 0.0002 | 0.0033 | 0.0033 |
| 8 | 117440 | 119230 | -0.0000 | -0.0000 | -0.0000 | -0.0000 | 0.0000 | 0.0038 | 0.0038 |
| 9 | 132350 | 134140 | -0.0000 | +0.0000 | -0.0000 | -0.0003 | 0.0003 | 0.0027 | 0.0027 |
| 10 | 147250 | 149040 | -0.0000 | -0.0000 | -0.0000 | 0.0000 | -0.0000 | 0.0030 | 0.0030 |

## Equalization Diagnostic — Conclusions

### 1. Does voltage mismatch reduce during rest?
**ALREADY BALANCED — no measurable mismatch to reduce.**

- Mean |ΔV| during rest1 (post-discharge): 0.0076 µV
- Mean |ΔV| during rest2 (post-charge): 0.0078 µV
- Both are below the noise floor (50 µV).

**Why**: The N11 test uses SequenceAPackBlock with equal contact resistances (Rc_A = Rc_B = 0.10 Ω) and identical initial SOC for both cells. Under these conditions the two cells stay in near-perfect voltage balance throughout charge and discharge, leaving no measurable ΔV to equalize during rest.

**Implication for future tests**: To observe meaningful equalization the test must start with either (a) different initial SOC or (b) mismatched contact resistances — conditions that match a real-world aged-cell scenario.

### 2. Is current direction consistent with cross-charging?
**No equalization current detected** (peak < 100 µA).
- Max peak cell current across all rest periods: 6.1 µA
- Pack is effectively open-circuit during rest (current_source = 0 A).
- No cross-charging observable; any ΔV change is internal diffusion relaxation.

### 3. Are there spikes at rest entry/exit?
**No anomalous spikes detected.** Current remains below noise floor throughout all rest phases.
Entry/exit transitions are smooth.

### 4. Is the behavior stable across 10 cycles?
**YES — Stable and consistent.** All 10 cycles show the same pattern:
  - ΔV ≈ 0 throughout (max observed: 0.0 µV)
  - Peak rest current < 100 µA in every cycle
  - Cell-current CoV across cycles: 0.47

## Artifacts
- CSV: `rest_equalization_summary.csv`
- Plots: `rest_equalization_plots.png`
