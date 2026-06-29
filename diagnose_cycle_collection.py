"""Diagnostic script: Verify cycle data collection vs "Cycles Simulated" metric."""

import streamlit as st
import pickle
import os

# Try to load the last simulation from session state cache
cache_file = "/tmp/pathsim_last_simulation.pkl"

print("=" * 80)
print("CYCLE DATA COLLECTION DIAGNOSTIC")
print("=" * 80)

if os.path.exists(cache_file):
    print(f"\nLoading cached simulation from {cache_file}...")
    try:
        with open(cache_file, "rb") as f:
            cached_data = pickle.load(f)
        
        # Extract key data
        sim_result = cached_data.get("sim_result")
        stored_signature = cached_data.get("stored_signature", {})
        cycle_evolution_records = cached_data.get("cycle_evolution_records", [])
        
        if sim_result:
            print("\n" + "=" * 80)
            print("SIMULATION RESULT")
            print("=" * 80)
            print(f"sim_result.completed_cycles: {sim_result.completed_cycles}")
            print(f"sim_result.stop_reason: {sim_result.stop_reason}")
            print(f"len(sim_result.cycle_index_trace): {len(sim_result.cycle_index_trace)}")
            print(f"len(sim_result.time_trace): {len(sim_result.time_trace)}")
            
            # Unique cycles in trace
            unique_cycles_in_trace = set(int(c) for c in sim_result.cycle_index_trace)
            print(f"Unique cycles in cycle_index_trace: {len(unique_cycles_in_trace)}")
            print(f"Min cycle: {min(unique_cycles_in_trace)}, Max cycle: {max(unique_cycles_in_trace)}")
        
        if stored_signature:
            print("\n" + "=" * 80)
            print("STORED SIGNATURE (Input Parameters)")
            print("=" * 80)
            cycles_simulated_requested = int(stored_signature.get("cycle_count", 1))
            print(f"Requested cycle_count: {cycles_simulated_requested}")
            print(f"Simulation mode: {stored_signature.get('simulation_mode')}")
            print(f"Backend: {stored_signature.get('cell_model_backend')}")
        
        print("\n" + "=" * 80)
        print("CYCLE EVOLUTION RECORDS (Collected Metrics)")
        print("=" * 80)
        print(f"Total cycle_metrics records: {len(cycle_evolution_records)}")
        
        if cycle_evolution_records:
            print("\nFirst 10 cycles:")
            for m in cycle_evolution_records[:10]:
                print(f"  Cycle {m['cycle']:3d}: reff_a={m['reff_a']:8.5f}, reff_b={m['reff_b']:8.5f}, "
                      f"end_v_a={m['end_voltage_a']:6.3f}, end_v_b={m['end_voltage_b']:6.3f}")
            
            if len(cycle_evolution_records) > 20:
                print(f"\n  ... ({len(cycle_evolution_records) - 20} more cycles) ...")
                print("\nLast 10 cycles:")
                for m in cycle_evolution_records[-10:]:
                    print(f"  Cycle {m['cycle']:3d}: reff_a={m['reff_a']:8.5f}, reff_b={m['reff_b']:8.5f}, "
                          f"end_v_a={m['end_voltage_a']:6.3f}, end_v_b={m['end_voltage_b']:6.3f}")
        
        # Comparison
        print("\n" + "=" * 80)
        print("COMPARISON: What UI Reports vs What Data Exists")
        print("=" * 80)
        print(f"UI 'Cycles Simulated' metric shows: {cycles_simulated_requested}")
        print(f"Actual unique cycles in trace: {len(unique_cycles_in_trace)}")
        print(f"Cycle metric records collected: {len(cycle_evolution_records)}")
        
        print("\n" + "=" * 80)
        print("INVESTIGATION RESULT")
        print("=" * 80)
        
        if cycles_simulated_requested > len(cycle_evolution_records):
            print(f"❌ DATA COLLECTION ISSUE:")
            print(f"   Requested {cycles_simulated_requested} cycles")
            print(f"   But only {len(cycle_evolution_records)} cycle records were collected")
            print(f"   Gap: {cycles_simulated_requested - len(cycle_evolution_records)} missing cycles")
            
            # Show which cycles are missing
            collected_cycle_nums = set(m['cycle'] for m in cycle_evolution_records)
            expected_cycle_nums = set(range(1, cycles_simulated_requested + 1))
            missing_cycles = expected_cycle_nums - collected_cycle_nums
            if missing_cycles:
                print(f"\n   Missing cycle numbers: {sorted(missing_cycles)[:20]}")
                if len(missing_cycles) > 20:
                    print(f"   ... and {len(missing_cycles) - 20} more")
        else:
            print(f"✓ DATA COLLECTION OK:")
            print(f"   Requested {cycles_simulated_requested} cycles")
            print(f"   Collected {len(cycle_evolution_records)} cycle records")
            print(f"   Match: YES")
        
    except Exception as e:
        print(f"ERROR loading cache: {e}")
        import traceback
        traceback.print_exc()
else:
    print(f"\nNo cached simulation found at {cache_file}")
    print("Run simulation in Streamlit first, then refresh this script.")

print("\n" + "=" * 80)
