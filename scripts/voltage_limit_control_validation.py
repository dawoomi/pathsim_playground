"""Gate N10.5: Voltage-limit-aware charge control validation.

Tests the new voltage limit checking in cycle termination logic.
Demonstrates that charge cycles terminate when cells reach max voltage,
preventing continued CC charge against the PyBaMM voltage event surface.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
import sys
from typing import List

import numpy as np
from pathsim import Connection, Simulation
from pathsim.blocks import Constant

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pybamm_cell_model import PyBaMMCellModel
from sequence_a_pack_block import SequenceAPackBlock
from simulation_engine import _cycle_end_reason

# ─── config ───────────────────────────────────────────────────────────────────

@dataclass
class TraceRow:
    cycle_id: str
    step_index: int
    time_s: float
    soc_a_pct: float
    soc_b_pct: float
    va_v: float
    vb_v: float
    ia_a: float
    ib_a: float
    termination_reason: str = ""
    terminated: bool = False


@dataclass
class CycleResult:
    cycle_id: str
    trace: List[TraceRow] = field(default_factory=list)
    terminated_at_voltage: bool = False
    voltage_limit_v: float = 4.20


# ─── test ─────────────────────────────────────────────────────────────────────

def _run_charge_cycle_with_voltage_limit(
    cycle_id: str,
    cell_a: PyBaMMCellModel,
    cell_b: PyBaMMCellModel,
    pack_block: SequenceAPackBlock,
    charge_voltage_limit_v: float = 4.20,
    max_steps: int = 200,
) -> CycleResult:
    """Run a charge cycle with voltage-limit-aware termination."""
    result = CycleResult(cycle_id=cycle_id, voltage_limit_v=charge_voltage_limit_v)
    
    current_source = Constant(-2.0)  # 2A charge
    dt = 10.0
    
    sim = Simulation(
        blocks=[current_source, pack_block],
        connections=[Connection(current_source[0], pack_block[0])],
        dt=dt,
        log=False,
    )
    sim.reset(0.0)
    
    for step in range(max_steps):
        time_s = float(step * dt)
        
        # Sample voltages/SOC before step
        va = float(pack_block.cell_a.get_voltage())
        vb = float(pack_block.cell_b.get_voltage())
        soc_a = float(pack_block.cell_a.get_soc())
        soc_b = float(pack_block.cell_b.get_soc())
        
        # Step simulation
        sim.timestep(dt=dt, adaptive=False)
        
        # Get post-step currents
        ia = float(pack_block.outputs[0])
        ib = float(pack_block.outputs[1])
        
        # Check termination using voltage limit logic
        termination_reason = _cycle_end_reason(
            is_discharge=False,  # charge
            soc_a=soc_a,
            soc_b=soc_b,
            soc_lower_bound=0.0,
            soc_upper_bound=100.0,
            va=va,
            vb=vb,
            discharge_voltage_only=False,
            charge_voltage_only=False,
            discharge_voltage_cutoff_v=2.5,
            charge_voltage_limit_v=charge_voltage_limit_v,
        )
        
        row = TraceRow(
            cycle_id=cycle_id,
            step_index=step,
            time_s=time_s,
            soc_a_pct=soc_a,
            soc_b_pct=soc_b,
            va_v=va,
            vb_v=vb,
            ia_a=ia,
            ib_a=ib,
            termination_reason=termination_reason,
            terminated=(bool(termination_reason) and "voltage limit" in termination_reason.lower()),
        )
        result.trace.append(row)
        
        # Check if voltage limit was the reason
        if termination_reason and "voltage limit" in termination_reason.lower():
            result.terminated_at_voltage = True
            print(f"  {cycle_id}: Terminated at step {step} ({time_s:.0f}s) due to voltage limit")
            print(f"    Va={va:.4f}V, Vb={vb:.4f}V, limit={charge_voltage_limit_v:.2f}V")
            print(f"    Ia={ia:.4f}A, Ib={ib:.4f}A")
            break
    
    return result


# ─── main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    root = ROOT
    csv_path = root / "voltage_limit_control_trace.csv"
    
    # Initialize cells
    cell_a = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")
    cell_b = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=80.0, parameter_set="Chen2020")
    
    # Initialize pack block
    pack_block = SequenceAPackBlock(cell_a, cell_b, rc_a_ohm=0.10, rc_b_ohm=0.10)
    
    # Run charge cycle with voltage limit control
    print("Running charge cycle with voltage-limit-aware termination...", flush=True)
    result = _run_charge_cycle_with_voltage_limit(
        "Charge-VoltageControl",
        cell_a,
        cell_b,
        pack_block,
        charge_voltage_limit_v=4.20,
        max_steps=200,
    )
    
    # Write CSV
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "cycle_id", "step_index", "time_s", "soc_a_pct", "soc_b_pct",
            "va_v", "vb_v", "ia_a", "ib_a", "termination_reason", "terminated"
        ])
        w.writeheader()
        for row in result.trace:
            w.writerow(row.__dict__)
    
    # Print summary
    print(f"\nSummary:")
    print(f"  Total steps: {len(result.trace)}")
    print(f"  Terminated at voltage limit: {result.terminated_at_voltage}")
    print(f"  Duration: {result.trace[-1].time_s if result.trace else 0:.0f}s")
    
    if result.trace:
        final = result.trace[-1]
        print(f"  Final state: Va={final.va_v:.4f}V, Vb={final.vb_v:.4f}V")
        print(f"  Final current: Ia={final.ia_a:.4f}A, Ib={final.ib_a:.4f}A")
        print(f"  Final SOC: A={final.soc_a_pct:.1f}%, B={final.soc_b_pct:.1f}%")
        if final.termination_reason:
            print(f"  Termination: {final.termination_reason}")
    
    print(f"\ncsv={csv_path}")


if __name__ == "__main__":
    main()
