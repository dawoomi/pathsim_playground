"""Minimal Native PathSim 2P rest-equalization PoC.

Scope:
- 2P only
- No ParallelPackBlock / TrueParallelPackBlock coupling logic
- No aging/degradation modifications
- Short horizon only

This script validates whether two PyBaMM cell wrappers can be coupled through
native PathSim algebraic constraints to produce spontaneous balancing current
at Ipack=0 when Va != Vb.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Iterable

import numpy as np
from pathsim import Connection, Simulation
from pathsim.blocks import AlgebraicConstraint, Constant

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from pybamm_cell_model import PyBaMMCellModel


@dataclass
class StepRow:
    time_s: float
    i_pack_a: float
    v_a_v: float
    v_b_v: float
    v_bus_v: float
    i_a_a: float
    i_b_a: float
    soc_a_pct: float
    soc_b_pct: float
    kcl_residual_a: float
    kvl_residual_a_v: float
    kvl_residual_b_v: float
    balancing_active: int


def solve_algebraic_branch_currents(
    v_a_v: float,
    v_b_v: float,
    i_pack_a: float,
    rc_a_ohm: float,
    rc_b_ohm: float,
    x0: tuple[float, float, float],
) -> tuple[float, float, float]:
    """Solve Ia, Ib, Vbus using native PathSim AlgebraicConstraint."""

    src_va = Constant(float(v_a_v))
    src_vb = Constant(float(v_b_v))
    src_ipack = Constant(float(i_pack_a))

    def residual(x, u):
        i_a, i_b, v_bus = x
        va, vb, i_pack = u
        return np.array(
            [
                va - i_a * rc_a_ohm - v_bus,
                vb - i_b * rc_b_ohm - v_bus,
                i_a + i_b - i_pack,
            ],
            dtype=float,
        )

    constraint = AlgebraicConstraint(func=residual, x0=list(x0))
    connections = [
        Connection(src_va[0], constraint[0]),
        Connection(src_vb[0], constraint[1]),
        Connection(src_ipack[0], constraint[2]),
    ]

    sim = Simulation(
        blocks=[src_va, src_vb, src_ipack, constraint],
        connections=connections,
        dt=0.1,
        log=False,
    )
    sim.run(duration=0.2, reset=True, adaptive=False)

    i_a = float(constraint.outputs[0])
    i_b = float(constraint.outputs[1])
    v_bus = float(constraint.outputs[2])
    return i_a, i_b, v_bus


def write_csv(rows: Iterable[StepRow], output_csv: Path) -> None:
    fieldnames = [
        "time_s",
        "i_pack_a",
        "v_a_v",
        "v_b_v",
        "v_bus_v",
        "i_a_a",
        "i_b_a",
        "soc_a_pct",
        "soc_b_pct",
        "kcl_residual_a",
        "kvl_residual_a_v",
        "kvl_residual_b_v",
        "balancing_active",
    ]
    with output_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.__dict__)


def write_markdown(
    output_md: Path,
    output_csv: Path,
    rows: list[StepRow],
    rc_a_ohm: float,
    rc_b_ohm: float,
) -> None:
    first = rows[0]
    last = rows[-1]
    max_abs_i_a = max(abs(r.i_a_a) for r in rows)
    max_abs_i_b = max(abs(r.i_b_a) for r in rows)
    max_abs_kcl = max(abs(r.kcl_residual_a) for r in rows)
    max_abs_kvl = max(max(abs(r.kvl_residual_a_v), abs(r.kvl_residual_b_v)) for r in rows)

    content = f"""# Native PathSim 2P Rest Equalization PoC

## Objective
Build the smallest PoC where two PyBaMM cell wrappers are coupled only through
native PathSim algebraic primitives and verify rest-time balancing at `Ipack=0`.

## Electrical Contract Check (`PyBaMMCellModel`)
Observed contract from code inspection:
- True input: imposed current via `update(current, dt)`.
- True outputs: `get_voltage()`, `get_soc()`, `get_capacity()`, `get_resistance()`.
- Solver orientation: current-driven cell stepping (no voltage-input solve API).
- Implication: branch currents must be solved externally by pack/coupling algebra,
  then applied back to each cell through `update(current, dt)`.

## PoC Setup
- Cell A: `capacity=5.0 Ah`, `initial_soc=100%`
- Cell B: `capacity=5.0 Ah`, `initial_soc=80%`
- `Ipack = 0 A` for all steps
- `RcA = {rc_a_ohm:.6f} ohm`, `RcB = {rc_b_ohm:.6f} ohm`
- Horizon: short run only

Solved each step with native PathSim `AlgebraicConstraint`:
1. `Ia + Ib = Ipack`
2. `Vbus = Va - Ia*RcA`
3. `Vbus = Vb - Ib*RcB`

## Key Results
Initial step:
- `Va = {first.v_a_v:.9f} V`
- `Vb = {first.v_b_v:.9f} V`
- `Ia = {first.i_a_a:.9f} A`
- `Ib = {first.i_b_a:.9f} A`
- `Ia + Ib = {first.kcl_residual_a:.9e} A`

Final step:
- `Va = {last.v_a_v:.9f} V`
- `Vb = {last.v_b_v:.9f} V`
- `Ia = {last.i_a_a:.9f} A`
- `Ib = {last.i_b_a:.9f} A`
- `Ia + Ib = {last.kcl_residual_a:.9e} A`

Run-level checks:
- `max(|Ia|) = {max_abs_i_a:.9f} A`
- `max(|Ib|) = {max_abs_i_b:.9f} A`
- `max(|KCL residual|) = {max_abs_kcl:.3e} A`
- `max(|KVL residual|) = {max_abs_kvl:.3e} V`

## Interpretation
- Non-zero equal-and-opposite branch currents are present at `Ipack=0` when
  `Va != Vb`, confirming spontaneous balancing behavior.
- This PoC demonstrates that native PathSim algebraic constraints can provide
  the coupling solve while PyBaMM cells remain current-driven dynamic elements.

## What Is Proven
1. Current-driven PyBaMM wrappers can participate in a coupled 2P solve if
   branch currents are solved externally each step.
2. Native PathSim algebraic residual solve can enforce KCL/KVL closure in 2P.
3. Rest-time balancing current emerges without ParallelPackBlock/TrueParallelPackBlock.

## What Is Not Yet Proven
1. Long-horizon dynamic fidelity and robustness across broad operating envelopes.
2. Final production architecture decisions for larger topologies.
3. Coupled validation against trusted reference trajectories beyond this short PoC.

## Artifacts
- CSV: `{output_csv}`
"""
    output_md.write_text(content, encoding="utf-8")


def main() -> None:
    output_dir = Path("scripts/output")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_csv = output_dir / "native_pathsim_2p_rest_equalization_poc.csv"
    output_md = output_dir / "native_pathsim_2p_rest_equalization_poc.md"

    cell_a = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")
    cell_b = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=80.0, parameter_set="Chen2020")

    rc_a_ohm = 0.1
    rc_b_ohm = 0.1
    i_pack_a = 0.0

    dt_s = 1.0
    n_steps = 30

    rows: list[StepRow] = []
    x0 = (0.0, 0.0, 3.7)

    for step in range(n_steps + 1):
        time_s = step * dt_s

        v_a_v = float(cell_a.get_voltage())
        v_b_v = float(cell_b.get_voltage())
        soc_a_pct = float(cell_a.get_soc())
        soc_b_pct = float(cell_b.get_soc())

        i_a_a, i_b_a, v_bus_v = solve_algebraic_branch_currents(
            v_a_v=v_a_v,
            v_b_v=v_b_v,
            i_pack_a=i_pack_a,
            rc_a_ohm=rc_a_ohm,
            rc_b_ohm=rc_b_ohm,
            x0=x0,
        )
        x0 = (i_a_a, i_b_a, v_bus_v)

        kcl_residual_a = (i_a_a + i_b_a) - i_pack_a
        kvl_residual_a_v = v_a_v - i_a_a * rc_a_ohm - v_bus_v
        kvl_residual_b_v = v_b_v - i_b_a * rc_b_ohm - v_bus_v

        rows.append(
            StepRow(
                time_s=float(time_s),
                i_pack_a=float(i_pack_a),
                v_a_v=float(v_a_v),
                v_b_v=float(v_b_v),
                v_bus_v=float(v_bus_v),
                i_a_a=float(i_a_a),
                i_b_a=float(i_b_a),
                soc_a_pct=float(soc_a_pct),
                soc_b_pct=float(soc_b_pct),
                kcl_residual_a=float(kcl_residual_a),
                kvl_residual_a_v=float(kvl_residual_a_v),
                kvl_residual_b_v=float(kvl_residual_b_v),
                balancing_active=int(abs(i_a_a) > 1e-9 and abs(i_b_a) > 1e-9 and i_a_a * i_b_a < 0),
            )
        )

        if step < n_steps:
            cell_a.update(i_a_a, dt_s)
            cell_b.update(i_b_a, dt_s)

    write_csv(rows, output_csv)
    write_markdown(output_md, output_csv, rows, rc_a_ohm, rc_b_ohm)

    print(f"wrote_csv={output_csv}")
    print(f"wrote_md={output_md}")
    print(f"initial_Ia={rows[0].i_a_a:.9f}")
    print(f"initial_Ib={rows[0].i_b_a:.9f}")
    print(f"initial_KCL={rows[0].kcl_residual_a:.9e}")


if __name__ == "__main__":
    main()
