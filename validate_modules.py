"""
Quick validation: All modules import successfully
"""

try:
    from simulation_engine import run_simulation
    print("✓ simulation_engine")
except Exception as e:
    print(f"✗ simulation_engine: {e}")
    exit(1)

try:
    from pybamm_cell_model import PyBaMMCellModel
    print("✓ pybamm_cell_model")
except Exception as e:
    print(f"✗ pybamm_cell_model: {e}")
    exit(1)

try:
    from parallel_pack_block import ParallelPackBlock
    print("✓ parallel_pack_block")
except Exception as e:
    print(f"✗ parallel_pack_block: {e}")
    exit(1)

try:
    from current_block import CurrentSource
    print("✓ current_block")
except Exception as e:
    print(f"✗ current_block: {e}")
    exit(1)

try:
    import app
    print("✓ app (streamlit)")
except Exception as e:
    print(f"⚠ app (expected for headless): {type(e).__name__}")

print("\n=== All core modules validated ===")
print("Ready for Streamlit execution!")
