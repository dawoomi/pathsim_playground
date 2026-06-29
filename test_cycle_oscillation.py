"""Test: Current oscillation during charge/discharge cycle."""

from pathsim import Connection
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from pybamm_cell_model import PyBaMMCellModel

print("=" * 70)
print("TEST: Full cycle (Discharge → Charge) with DFN Effective Resistance")
print("=" * 70)

cell_a = PyBaMMCellModel(capacity_ah=3.2, initial_soc_pct=95.0, parameter_set='Chen2020')
cell_b = PyBaMMCellModel(capacity_ah=2.9, initial_soc_pct=95.0, parameter_set='Chen2020')

source = CurrentSource(current=6.1)
pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b, current_sharing_source='DFN Effective Resistance')

ia_trace = []
ib_trace = []
soc_a_trace = []
soc_b_trace = []

# Discharge: 100 steps at +6.1A
print("\n[DISCHARGE PHASE: 6.1 A for 100 steps]")
pack.inputs[0] = 6.1
for t in range(100):
    pack.update(float(t))
    ia_trace.append(float(pack.outputs[0]))
    ib_trace.append(float(pack.outputs[1]))
    soc_a_trace.append(float(pack.outputs[2]))
    soc_b_trace.append(float(pack.outputs[3]))
    
    if t % 20 == 0:
        print(f"  Step {t:3d}: IA={ia_trace[-1]:8.4f} A | IB={ib_trace[-1]:8.4f} A | SOC_A={soc_a_trace[-1]:6.2f}% | SOC_B={soc_b_trace[-1]:6.2f}%")

# Charge: 100 steps at -6.1A
print("\n[CHARGE PHASE: -6.1 A for 100 steps]")
pack.inputs[0] = -6.1
for t in range(100, 200):
    pack.update(float(t))
    ia_trace.append(float(pack.outputs[0]))
    ib_trace.append(float(pack.outputs[1]))
    soc_a_trace.append(float(pack.outputs[2]))
    soc_b_trace.append(float(pack.outputs[3]))
    
    if (t - 100) % 20 == 0:
        print(f"  Step {t:3d}: IA={ia_trace[-1]:8.4f} A | IB={ib_trace[-1]:8.4f} A | SOC_A={soc_a_trace[-1]:6.2f}% | SOC_B={soc_b_trace[-1]:6.2f}%")

# Analyze oscillation
print("\n" + "=" * 70)
print("OSCILLATION ANALYSIS")
print("=" * 70)

# Check for sign changes (indicating oscillation)
discharge_ia_signs = [1 if ia_trace[i] > 0 else (-1 if ia_trace[i] < 0 else 0) for i in range(100)]
discharge_ib_signs = [1 if ib_trace[i] > 0 else (-1 if ib_trace[i] < 0 else 0) for i in range(100)]
charge_ia_signs = [1 if ia_trace[i] > 0 else (-1 if ia_trace[i] < 0 else 0) for i in range(100, 200)]
charge_ib_signs = [1 if ib_trace[i] > 0 else (-1 if ib_trace[i] < 0 else 0) for i in range(100, 200)]

# Check for variance/jitter in current
import statistics

discharge_ia_var = statistics.variance(ia_trace[:100]) if len(set(ia_trace[:100])) > 1 else 0
discharge_ib_var = statistics.variance(ib_trace[:100]) if len(set(ib_trace[:100])) > 1 else 0
charge_ia_var = statistics.variance(ia_trace[100:200]) if len(set(ia_trace[100:200])) > 1 else 0
charge_ib_var = statistics.variance(ib_trace[100:200]) if len(set(ib_trace[100:200])) > 1 else 0

print(f"\nDISCHARGE phase variance:")
print(f"  IA variance: {discharge_ia_var:.10f}")
print(f"  IB variance: {discharge_ib_var:.10f}")

print(f"\nCHARGE phase variance:")
print(f"  IA variance: {charge_ia_var:.10f}")
print(f"  IB variance: {charge_ib_var:.10f}")

# Min/max current range
print(f"\nDISCHARGE current range:")
print(f"  IA: {min(ia_trace[:100]):.6f} ~ {max(ia_trace[:100]):.6f} A")
print(f"  IB: {min(ib_trace[:100]):.6f} ~ {max(ib_trace[:100]):.6f} A")

print(f"\nCHARGE current range:")
print(f"  IA: {min(ia_trace[100:200]):.6f} ~ {max(ia_trace[100:200]):.6f} A")
print(f"  IB: {min(ib_trace[100:200]):.6f} ~ {max(ib_trace[100:200]):.6f} A")

# Summary
has_oscillation = (discharge_ia_var > 1e-6 or discharge_ib_var > 1e-6 or 
                   charge_ia_var > 1e-6 or charge_ib_var > 1e-6)

print(f"\nOscillation detected: {'YES - Significant jitter' if has_oscillation else 'NO - Stable'}")
