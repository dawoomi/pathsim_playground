# Gate 6 Capacity Mismatch -> Voltage Mismatch

## Question

> Capacity mismatch가 결국 Voltage mismatch를 만들어내는가?

## Measurement Point

- First rest start boundary (just before rest begins after first discharge event)
- Recorded: SOC_A, SOC_B, OCV_A, OCV_B, Va-Vb

## Results

| case | cap_a [Ah] | cap_b [Ah] | SOC_A before rest [%] | SOC_B before rest [%] | OCV_A [V] | OCV_B [V] | OCV_A-OCV_B [V] | Va-Vb before rest [V] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 5.00 | 5.00 | 19.833333 | 19.833333 | 3.483862 | 3.483862 | 0.000000 | 0.000000 |
| B | 5.00 | 4.90 | 21.333333 | 19.829932 | 3.495868 | 3.483835 | 0.012033 | 0.000000 |
| C | 5.00 | 4.50 | 27.333333 | 19.814815 | 3.552691 | 3.483714 | 0.068977 | 0.000000 |

## Direct Answer

- Answer: YES
- Interpretation:
  - Case A (5.0/5.0) is the baseline with near-zero mismatch.
  - Cases B/C isolate capacity mismatch at identical initial SOC.
  - Non-zero OCV gap and/or Va-Vb at rest boundary indicates capacity mismatch can create voltage mismatch through SOC divergence.

## Delta vs Case A

- Case B: d(OCV gap)=0.012033 V, d(Va-Vb)=0.000000 V
- Case C: d(OCV gap)=0.068977 V, d(Va-Vb)=0.000000 V

- gate6_results.csv: scripts/output/true_parallel_gate6_capacity_to_voltage_20260713_183428/gate6_capacity_to_voltage_results.csv
