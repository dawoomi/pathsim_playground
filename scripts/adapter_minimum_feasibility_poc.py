"""Minimum adapter feasibility PoC.

Scope:
- PathSim algebraic solve for Ia, Ib, Vbus
- Current-driven PyBaMM wrappers consume solved currents
- Single timestep update with one follow-up solve
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
from pathsim import Connection, Simulation
from pathsim.blocks import AlgebraicConstraint, Constant

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pybamm_cell_model import PyBaMMCellModel


@dataclass
class SolveResult:
    va_v: float
    vb_v: float
    ia_a: float
    ib_a: float
    vbus_v: float
    kcl_residual_a: float
    kvl_residual_a_v: float
    kvl_residual_b_v: float


class MinimumAdapter:
    """Minimal bridge: network-solved currents -> PyBaMM current input."""

    def __init__(self, cell_a: PyBaMMCellModel, cell_b: PyBaMMCellModel):
        self.cell_a = cell_a
        self.cell_b = cell_b

    def sample_voltages(self) -> tuple[float, float]:
        return float(self.cell_a.get_voltage()), float(self.cell_b.get_voltage())

    def apply_currents(self, ia_a: float, ib_a: float, dt_s: float) -> None:
        self.cell_a.update(float(ia_a), float(dt_s))
        self.cell_b.update(float(ib_a), float(dt_s)
)


def solve_network(va_v: float, vb_v: float, ipack_a: float, rc_a_ohm: float, rc_b_ohm: float, x0: tuple[float, float, float]) -> SolveResult:
    src_va = Constant(float(va_v))
    src_vb = Constant(float(vb_v))
    src_ip = Constant(float(ipack_a))

    def residual(x, u):
        ia, ib, vbus = x
        va, vb, ipack = u
        return np.array([
            va - ia * rc_a_ohm - vbus,
            vb - ib * rc_b_ohm - vbus,
            ia + ib - ipack,
        ], dtype=float)

    ac = AlgebraicConstraint(func=residual, x0=list(x0))
    sim = Simulation(
        blocks=[src_va, src_vb, src_ip, ac],
        connections=[
            Connection(src_va[0], ac[0]),
            Connection(src_vb[0], ac[1]),
            Connection(src_ip[0], ac[2]),
        ],
        dt=0.1,
        log=False,
    )
    sim.run(duration=0.2, reset=True, adaptive=False)

    ia = float(ac.outputs[0])
    ib = float(ac.outputs[1])
    vbus = float(ac.outputs[2])

    return SolveResult(
        va_v=float(va_v),
        vb_v=float(vb_v),
        ia_a=ia,
        ib_a=ib,
        vbus_v=vbus,
        kcl_residual_a=float((ia + ib) - ipack_a),
        kvl_residual_a_v=float(va_v - ia * rc_a_ohm - vbus),
        kvl_residual_b_v=float(vb_v - ib * rc_b_ohm - vbus),
    )


def main() -> None:
    # Validation case requested by task
    ipack_a = 0.0
    rc_a_ohm = 0.1
    rc_b_ohm = 0.1
    dt_s = 10.0

    cell_a = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")
    cell_b = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=80.0, parameter_set="Chen2020")
    adapter = MinimumAdapter(cell_a, cell_b)

    # Solve at t_n
    va0, vb0 = adapter.sample_voltages()
    s0 = solve_network(va0, vb0, ipack_a, rc_a_ohm, rc_b_ohm, x0=(0.0, 0.0, 0.5 * (va0 + vb0)))

    # Single timestep apply/update
    adapter.apply_currents(s0.ia_a, s0.ib_a, dt_s)

    # Next network solve with updated voltages
    va1, vb1 = adapter.sample_voltages()
    s1 = solve_network(va1, vb1, ipack_a, rc_a_ohm, rc_b_ohm, x0=(s0.ia_a, s0.ib_a, s0.vbus_v))

    # Feasibility checks on first solve
    tol = 1e-9
    checks = {
        "ia_nonzero": abs(s0.ia_a) > tol,
        "ib_nonzero": abs(s0.ib_a) > tol,
        "opposite_sign": s0.ia_a * s0.ib_a < 0.0,
        "kcl_near_zero": abs(s0.kcl_residual_a) <= tol,
        "kvl_near_zero": max(abs(s0.kvl_residual_a_v), abs(s0.kvl_residual_b_v)) <= tol,
    }
    result = "PASS" if all(checks.values()) else "FAIL"

    print(f"result={result}")
    print(f"t0_Va={s0.va_v:.9f}")
    print(f"t0_Vb={s0.vb_v:.9f}")
    print(f"t0_Ia={s0.ia_a:.9f}")
    print(f"t0_Ib={s0.ib_a:.9f}")
    print(f"t0_Vbus={s0.vbus_v:.9f}")
    print(f"t0_KCL={s0.kcl_residual_a:.9e}")
    print(f"t0_KVL_A={s0.kvl_residual_a_v:.9e}")
    print(f"t0_KVL_B={s0.kvl_residual_b_v:.9e}")
    print(f"t1_Va={s1.va_v:.9f}")
    print(f"t1_Vb={s1.vb_v:.9f}")
    print(f"t1_Ia={s1.ia_a:.9f}")
    print(f"t1_Ib={s1.ib_a:.9f}")
    print(f"check_ia_nonzero={checks['ia_nonzero']}")
    print(f"check_ib_nonzero={checks['ib_nonzero']}")
    print(f"check_opposite_sign={checks['opposite_sign']}")
    print(f"check_kcl_near_zero={checks['kcl_near_zero']}")
    print(f"check_kvl_near_zero={checks['kvl_near_zero']}")


if __name__ == "__main__":
    main()
