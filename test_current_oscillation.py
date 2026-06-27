"""Quick test: Current oscillation in DFN Effective Resistance mode."""

from pathsim import Connection
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from pybamm_cell_model import PyBaMMCellModel

# Setup
cell_a = PyBaMMCellModel(capacity_ah=3.2, initial_soc_pct=95.0, parameter_set='Chen2020')
cell_b = PyBaMMCellModel(capacity_ah=2.9, initial_soc_pct=95.0, parameter_set='Chen2020')

print("=" * 60)
print("MODE 1: Placeholder Resistance")
print("=" * 60)

source1 = CurrentSource(current=6.1)
pack1 = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b, current_sharing_source='Placeholder Resistance')
pack1.inputs[0] = 6.1

ia_trace1 = []
ib_trace1 = []
for t in range(10):
    pack1.update(float(t))
    ia_trace1.append(pack1.outputs[0])
    ib_trace1.append(pack1.outputs[1])
    print(f"Step {t:2d}: IA={float(ia_trace1[-1]):8.4f} A | IB={float(ib_trace1[-1]):8.4f} A")

print("\n" + "=" * 60)
print("MODE 2: DFN Effective Resistance")
print("=" * 60)

cell_a2 = PyBaMMCellModel(capacity_ah=3.2, initial_soc_pct=95.0, parameter_set='Chen2020')
cell_b2 = PyBaMMCellModel(capacity_ah=2.9, initial_soc_pct=95.0, parameter_set='Chen2020')

source2 = CurrentSource(current=6.1)
pack2 = ParallelPackBlock(cell_a=cell_a2, cell_b=cell_b2, current_sharing_source='DFN Effective Resistance')
pack2.inputs[0] = 6.1

ia_trace2 = []
ib_trace2 = []
for t in range(10):
    pack2.update(float(t))
    ia_trace2.append(pack2.outputs[0])
    ib_trace2.append(pack2.outputs[1])
    print(f"Step {t:2d}: IA={float(ia_trace2[-1]):8.4f} A | IB={float(ib_trace2[-1]):8.4f} A")

print("\n" + "=" * 60)
print("DELTA ANALYSIS")
print("=" * 60)

ia_deltas = [abs(float(ia_trace2[i]) - float(ia_trace1[i])) for i in range(len(ia_trace1))]
ib_deltas = [abs(float(ib_trace2[i]) - float(ib_trace1[i])) for i in range(len(ib_trace1))]

print(f"Max IA delta: {max(ia_deltas):.8f} A")
print(f"Max IB delta: {max(ib_deltas):.8f} A")
print(f"Mean IA delta: {sum(ia_deltas)/len(ia_deltas):.8f} A")
print(f"Mean IB delta: {sum(ib_deltas)/len(ib_deltas):.8f} A")

# Check for oscillation (sign changes)
ia_signs = [1 if float(ia_trace2[i]) > 0 else -1 for i in range(len(ia_trace2))]
ib_signs = [1 if float(ib_trace2[i]) > 0 else -1 for i in range(len(ib_trace2))]

ia_oscillates = sum(1 for i in range(1, len(ia_signs)) if ia_signs[i] != ia_signs[i-1]) > 0
ib_oscillates = sum(1 for i in range(1, len(ib_signs)) if ib_signs[i] != ib_signs[i-1]) > 0

print(f"\nCurrent oscillation detected:")
print(f"  IA: {'YES' if ia_oscillates else 'NO'}")
print(f"  IB: {'YES' if ib_oscillates else 'NO'}")
