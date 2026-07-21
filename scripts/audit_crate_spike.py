"""Audit Cell B C-rate spike at rest/phase transition boundary."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pathsim import Connection, Simulation
from pybamm_cell_model import PyBaMMCellModel
from parallel_pack_block import ParallelPackBlock
from current_block import CurrentSource
from simulation_engine import (
    SimulationConfig,
    UPPER_VOLTAGE_CUTOFF_KEY,
    apply_derived_upper_voltage_cutoff,
    derive_charge_voltage_limit,
    run_simulation,
)


def _run_audit_test() -> tuple[Any, Path]:
    """Run 2-cycle test and export detailed trace."""
    charge_target_v = 4.20
    charge_limit_v = derive_charge_voltage_limit(charge_target_v)
    upper_cutoff_v = charge_target_v + 0.10

    overrides = apply_derived_upper_voltage_cutoff({}, charge_target_v)

    cell_a = PyBaMMCellModel(
        capacity_ah=3.0,
        initial_soc_pct=99.9,
        parameter_set="Chen2020",
        parameter_overrides=overrides,
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=2.7,
        initial_soc_pct=99.9,
        parameter_set="Chen2020",
        parameter_overrides=overrides,
    )

    pack = ParallelPackBlock(cell_a, cell_b, current_sharing_source="Placeholder Resistance")
    current_source = CurrentSource(0.0)
    connections = [Connection(current_source[0], pack[0])]
    blocks = [current_source, pack]

    sim_config = SimulationConfig(
        charge_voltage_target_v=charge_target_v,
        charge_voltage_limit_v=charge_limit_v,
        cv_entry_v_per_cell=charge_target_v,
        safety_max_cell_v=charge_limit_v,
        discharge_voltage_cutoff_v=3.0,
        discharge_voltage_limit_v=3.0,
        cv_safety_timeout_s=43200.0,
    )

    result = run_simulation(
        blocks=blocks,
        connections=connections,
        current_source=current_source,
        parallel_pack=pack,
        dt=1.0,
        simulation_mode="Full Cycle Mode",
        sim_duration=None,
        max_cycle_time=20000.0,
        pack_current=5.7,
        cycle_count=1,
        alternate_charge_discharge=True,
        soc_lower_bound=0.0,
        soc_upper_bound=100.0,
        rest_duration_s=1800.0,
        sim_config=sim_config,
    )

    # Write detailed trace CSV
    trace_path = ROOT / "cell_b_crate_spike_audit_trace.csv"
    
    with trace_path.open("w", newline="", encoding="utf-8") as fp:
        fieldnames = [
            "idx",
            "time_s",
            "cycle_idx",
            "ia_a",
            "ib_a",
            "ipack_a",
            "va_v",
            "vb_v",
            "soc_a_pct",
            "soc_b_pct",
            "capacity_a_ah",
            "capacity_b_ah",
            "cell_a_crate",
            "cell_b_crate",
            "vbus_v",
            "v_gap_v",
            "kcl_residual_a",
            "kvl_residual_a_v",
            "kvl_residual_b_v",
            "wrapper_err",
        ]
        writer = csv.DictWriter(fp, fieldnames=fieldnames)
        writer.writeheader()
        
        cap_a = pack.cell_a.capacity_ah
        cap_b = pack.cell_b.capacity_ah
        
        for idx in range(len(result.time_trace)):
            time_s = result.time_trace[idx]
            cycle_idx = result.cycle_index_trace[idx]
            ia = result.ia_trace[idx]
            ib = result.ib_trace[idx]
            ipack = ia + ib
            va = result.va_trace[idx]
            vb = result.vb_trace[idx]
            soc_a = result.soc_a_trace[idx]
            soc_b = result.soc_b_trace[idx]
            kcl = result.kcl_residual_trace[idx] if hasattr(result, 'kcl_residual_trace') else 0.0
            kvl_a = result.kvl_residual_a_trace[idx] if hasattr(result, 'kvl_residual_a_trace') else 0.0
            kvl_b = result.kvl_residual_b_trace[idx] if hasattr(result, 'kvl_residual_b_trace') else 0.0
            wrapper = int(result.wrapper_err_trace[idx]) if hasattr(result, 'wrapper_err_trace') else 0
            
            # Calculate C-rates
            cell_a_crate = ia / cap_a if cap_a > 0 else 0.0
            cell_b_crate = ib / cap_b if cap_b > 0 else 0.0
            vbus = (va + vb) / 2.0
            v_gap = va - vb
            
            writer.writerow({
                "idx": idx,
                "time_s": f"{time_s:.1f}",
                "cycle_idx": cycle_idx,
                "ia_a": f"{ia:.6f}",
                "ib_a": f"{ib:.6f}",
                "ipack_a": f"{ipack:.6f}",
                "va_v": f"{va:.6f}",
                "vb_v": f"{vb:.6f}",
                "soc_a_pct": f"{soc_a:.3f}",
                "soc_b_pct": f"{soc_b:.3f}",
                "capacity_a_ah": f"{cap_a:.3f}",
                "capacity_b_ah": f"{cap_b:.3f}",
                "cell_a_crate": f"{cell_a_crate:.6f}",
                "cell_b_crate": f"{cell_b_crate:.6f}",
                "vbus_v": f"{vbus:.6f}",
                "v_gap_v": f"{v_gap:.6f}",
                "kcl_residual_a": f"{kcl:.3e}",
                "kvl_residual_a_v": f"{kvl_a:.3e}",
                "kvl_residual_b_v": f"{kvl_b:.3e}",
                "wrapper_err": wrapper,
            })
    
    return result, trace_path


def _analyze_crate_spike(trace_path: Path) -> None:
    """Analyze Cell B C-rate data to find spike."""
    rows = []
    with trace_path.open("r", encoding="utf-8") as fp:
        reader = csv.DictReader(fp)
        rows = list(reader)
    
    print("[AUDIT] Analyzing Cell B C-rate data...")
    print(f"[AUDIT] Total rows: {len(rows)}")
    
    # Find max Cell B C-rate
    max_crate_idx = -1
    max_crate_val = 0.0
    
    for idx, row in enumerate(rows):
        crate = float(row["cell_b_crate"])
        if abs(crate) > max_crate_val:
            max_crate_val = abs(crate)
            max_crate_idx = idx
    
    print(f"\n[AUDIT] Peak Cell B C-rate:")
    print(f"  Index: {max_crate_idx}")
    print(f"  Magnitude: {max_crate_val:.6f} C")
    
    if max_crate_idx < 0:
        print("[AUDIT] No significant spike found")
        return
    
    # Extract window around spike (±20 samples for visibility)
    window = 20
    start_idx = max(0, max_crate_idx - window)
    end_idx = min(len(rows), max_crate_idx + window + 1)
    
    print(f"\n[AUDIT] Data window around peak (samples {start_idx} to {end_idx-1}):")
    print("")
    print(
        f"{'Idx':>4} {'Time':>8} {'Cycle':>2} "
        f"{'Ia [A]':>10} {'Ib [A]':>10} "
        f"{'CrA [C]':>10} {'CrB [C]':>10} "
        f"{'Va [V]':>8} {'Vb [V]':>8} {'Vgap':>8} "
        f"{'KCL':>10} {'Wrap':>1}"
    )
    print("-" * 130)
    
    for i in range(start_idx, end_idx):
        row = rows[i]
        time_s = float(row["time_s"])
        cycle_idx = int(row["cycle_idx"])
        ia = float(row["ia_a"])
        ib = float(row["ib_a"])
        crate_a = float(row["cell_a_crate"])
        crate_b = float(row["cell_b_crate"])
        va = float(row["va_v"])
        vb = float(row["vb_v"])
        vgap = float(row["v_gap_v"])
        kcl = float(row["kcl_residual_a"])
        wrapper = int(row["wrapper_err"])
        
        # Mark the peak
        peak_marker = " <--PEAK" if i == max_crate_idx else ""
        
        print(
            f"{i:4d} {time_s:8.1f} {cycle_idx:2d} "
            f"{ia:10.6f} {ib:10.6f} "
            f"{crate_a:10.6f} {crate_b:10.6f} "
            f"{va:8.6f} {vb:8.6f} {vgap:8.6f} "
            f"{kcl:10.3e} {wrapper:1d}{peak_marker}"
        )
    
    # Classify the phase
    peak_row = rows[max_crate_idx]
    peak_time = float(peak_row["time_s"])
    peak_ia = float(peak_row["ia_a"])
    peak_ib = float(peak_row["ib_a"])
    peak_ipack = peak_ia + peak_ib
    
    print(f"\n[AUDIT] Phase classification at peak:")
    print(f"  Time: {peak_time:.1f} s")
    print(f"  Ipack: {peak_ipack:.6f} A")
    
    # Determine phase based on current magnitude
    i_mag = abs(peak_ipack)
    if i_mag < 0.2:
        phase = "REST"
    elif peak_ipack < -1.0:
        phase = "CHARGE"
    elif peak_ipack > 1.0:
        phase = "DISCHARGE"
    else:
        phase = "TRANSITION"
    
    print(f"  Classified as: {phase}")
    
    # Check if spike is one-sample or sustained
    spike_threshold = 0.5 * max_crate_val
    sustained_count = 0
    for i in range(max(0, max_crate_idx - 5), min(len(rows), max_crate_idx + 6)):
        if abs(float(rows[i]["cell_b_crate"])) > spike_threshold:
            sustained_count += 1
    
    print(f"\n[AUDIT] Spike duration:")
    print(f"  Samples above 50% of peak: {sustained_count}")
    print(f"  Duration: {(sustained_count - 1) * 1.0:.1f} s (at dt=1.0s)")
    
    # Check KCL/KVL during spike
    kcl_during_spike = [float(rows[i]["kcl_residual_a"]) for i in range(max(0, max_crate_idx - 2), min(len(rows), max_crate_idx + 3))]
    kvl_a_during_spike = [float(rows[i]["kvl_residual_a_v"]) for i in range(max(0, max_crate_idx - 2), min(len(rows), max_crate_idx + 3))]
    kvl_b_during_spike = [float(rows[i]["kvl_residual_b_v"]) for i in range(max(0, max_crate_idx - 2), min(len(rows), max_crate_idx + 3))]
    
    print(f"\n[AUDIT] Residuals during spike (±2 samples):")
    print(f"  max |KCL|: {max(abs(x) for x in kcl_during_spike):.3e} A")
    print(f"  max |KVL_A|: {max(abs(x) for x in kvl_a_during_spike):.3e} V")
    print(f"  max |KVL_B|: {max(abs(x) for x in kvl_b_during_spike):.3e} V")
    
    if all(abs(x) < 1e-8 for x in kcl_during_spike + kvl_a_during_spike + kvl_b_during_spike):
        print(f"  Status: ✓ Near machine precision")
    else:
        print(f"  Status: ⚠ Residuals elevated during spike")
    
    # Root cause classification
    print(f"\n[AUDIT] Root cause analysis:")
    
    if phase == "TRANSITION":
        print(f"  ✓ Spike occurs at active → rest or rest → active boundary")
        print(f"  → Classification A: Physical equalization transient at phase boundary")
    elif abs(peak_ipack) < 0.2:
        print(f"  ✓ Spike occurs during REST phase")
        if sustained_count <= 2:
            print(f"  → Classification B: Sequence A step-boundary artifact (one-sample)")
        else:
            print(f"  → Classification A: Physical equalization transient during rest")
    elif abs(peak_ipack) > 2.0:
        print(f"  ✓ Spike occurs during active CHARGE/DISCHARGE")
        if sustained_count <= 1:
            print(f"  → Classification C: Plotting artifact or data export artifact")
        else:
            print(f"  → Classification D: Actual solver/wrapper issue")
    else:
        print(f"  ? Ambiguous phase classification")
        print(f"  → May need manual review")


def main():
    print("[AUDIT] Starting Cell B C-rate spike audit...")
    
    try:
        result, trace_path = _run_audit_test()
        _analyze_crate_spike(trace_path)
    except Exception as exc:
        print(f"[AUDIT] Error: {exc}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
