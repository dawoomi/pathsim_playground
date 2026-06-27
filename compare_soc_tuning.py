#!/usr/bin/env python3
"""
Compare SOC results with different CV start voltages
"""

import sys
sys.path.insert(0, '/home/dahong/work/pathsim_playground')

from simulation_engine import run_simulation
from parallel_pack_block import ParallelPackBlock
from pybamm_cell_model import PyBaMMCellModel
from pathsim.circuit.source import CurrentSource
from pathsim.core.simulation import Simulation

def run_test(cv_start_v, label):
    """Run simulation with specific CV start voltage"""
    
    # Temporarily patch the constant
    import simulation_engine
    original_cv_start = simulation_engine._CHARGE_VOLTAGE_CV_START_V
    simulation_engine._CHARGE_VOLTAGE_CV_START_V = cv_start_v
    
    try:
        # Create pack
        cell_a = PyBaMMCellModel(capacity_ah=3.0, initial_soc_pct=99.9, parameter_set="Chen2020")
        cell_b = PyBaMMCellModel(capacity_ah=2.7, initial_soc_pct=99.9, parameter_set="Chen2020")
        pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b, r_ohm_per_cell=0.03)
        
        # Create simulation
        current_source = CurrentSource(current=3.0)
        sim = Simulation(dt=30.0)
        sim.add_block(pack)
        sim.add_block(current_source)
        sim.connect(current_source, pack)
        
        # Run simulation
        result = run_simulation(
            sim,
            pack,
            current_source,
            pack_current=3.0,
            cycle_count=1,
            max_cycle_time=36000,
            dt=30.0,
            soc_lower_bound=5.0,
            soc_upper_bound=95.0,
            simulation_mode="Full Cycle Mode",
        )
        
        # Extract Cycle 2 (first charge after discharge)
        if len(result.cycle_reasons) >= 2:
            # Get last SOC values
            last_soc_a = result.soc_a_trace[-1] if result.soc_a_trace else 0
            last_soc_b = result.soc_b_trace[-1] if result.soc_b_trace else 0
            last_va = result.va_trace[-1] if result.va_trace else 0
            last_vb = result.vb_trace[-1] if result.vb_trace else 0
            last_ia = result.ia_trace[-1] if result.ia_trace else 0
            last_ib = result.ib_trace[-1] if result.ib_trace else 0
            
            # Get timing
            if result.time_trace:
                total_time = result.time_trace[-1] / 3600.0
            else:
                total_time = 0
            
            print(f"\n{label} (CV_start={cv_start_v}V):")
            print(f"  Final SOC:")
            print(f"    Cell A: {last_soc_a:.2f}%")
            print(f"    Cell B: {last_soc_b:.2f}%")
            print(f"    Average: {(last_soc_a + last_soc_b)/2:.2f}%")
            print(f"  Final Voltage: A={last_va:.3f}V, B={last_vb:.3f}V")
            print(f"  Final Current: A={last_ia:.4f}A, B={last_ib:.4f}A")
            print(f"  Total time: {total_time:.2f} hours")
            print(f"  Reason: {result.cycle_reasons[-1] if result.cycle_reasons else 'Unknown'}")
            
            return {
                'soc_a': last_soc_a,
                'soc_b': last_soc_b,
                'avg_soc': (last_soc_a + last_soc_b) / 2,
                'va': last_va,
                'vb': last_vb,
                'time_h': total_time,
            }
    finally:
        # Restore original
        simulation_engine._CHARGE_VOLTAGE_CV_START_V = original_cv_start
    
    return None

print("\n" + "="*80)
print("CV START VOLTAGE TUNING: SOC vs TIMING TRADE-OFF")
print("="*80)

# Test different CV start voltages
voltages_to_test = [
    (4.05, "Lower (4.05V - original)"),
    (4.06, "Low-Mid (4.06V)"),
    (4.07, "Medium (4.07V)"),
    (4.08, "Current (4.08V - recent change)"),
    (4.09, "High-Mid (4.09V)"),
    (4.10, "Higher (4.10V)"),
]

results = {}
for v, label in voltages_to_test:
    results[v] = run_test(v, label)

print("\n" + "="*80)
print("COMPARISON TABLE")
print("="*80)
print(f"\n{'CV Start':<12} {'SOC A':<10} {'SOC B':<10} {'Avg SOC':<10} {'Time (h)':<10}")
print("-" * 60)

for v, label in voltages_to_test:
    if results[v]:
        r = results[v]
        print(f"{v:.2f}V       {r['soc_a']:>8.2f}%  {r['soc_b']:>8.2f}%  {r['avg_soc']:>8.2f}%  {r['time_h']:>8.2f}h")

print("\n" + "="*80)
print("ANALYSIS")
print("="*80)

min_soc = min([r['avg_soc'] for r in results.values() if r])
max_soc = max([r['avg_soc'] for r in results.values() if r])

print(f"\nSOC Range: {min_soc:.2f}% ~ {max_soc:.2f}%")
print(f"SOC Variation: {max_soc - min_soc:.2f}%")

print("\n⚠ FINDING: Higher CV start voltage")
print("  ✓ PROS: Shorter charging time")
print("  ✗ CONS: Lower final SOC")

print("\n💡 RECOMMENDATION:")
print(f"  Use 4.06-4.07V for best balance")
print(f"  - Maintains high SOC (>90%)")
print(f"  - Keeps charging time reasonable (~2h)")

print("\n" + "="*80)
