"""Sequence A adapter block for parallel pack with algebraic network coupling."""

from __future__ import annotations

import numpy as np
from pathsim import Connection, Simulation
from pathsim.blocks import AlgebraicConstraint, Block, Constant

from pybamm_cell_model import PyBaMMCellModel


class SequenceAPackBlock(Block):
    """
    Parallel pack with Sequence A algebraic network coupling.

    Replaces resistance-weighted current divider with KCL/KVL-based solver.

    Inputs
    ------
    pack_current : float
        Total pack current [A].

    Outputs
    -------
    cellA_current : float
        Current through cell A [A].
    cellB_current : float
        Current through cell B [A].
    cellA_soc : float
        State of charge for cell A [%].
    cellB_soc : float
        State of charge for cell B [%].

    Sequence A Timing
    -----------------
    1. Sample Va_n, Vb_n from cell wrappers at t_n
    2. Solve Ia_n, Ib_n, Vbus_n from algebraic KCL/KVL network
    3. Apply Ia_n, Ib_n to cell wrappers via update(current, dt)
    4. Advance cell states over dt to t_{n+1}

    Contact Resistance Parameters
    ----------------------------
    RcA, RcB: contact resistances between each cell and bus [Ω]
    """

    input_port_labels = {"pack_current": 0}
    output_port_labels = {
        "cellA_current": 0,
        "cellB_current": 1,
        "cellA_soc": 2,
        "cellB_soc": 3,
    }

    def __init__(
        self,
        cell_a: PyBaMMCellModel,
        cell_b: PyBaMMCellModel,
        rc_a_ohm: float = 0.10,
        rc_b_ohm: float = 0.10,
    ):
        super().__init__()
        self.cell_a = cell_a
        self.cell_b = cell_b
        self.rc_a_ohm = float(rc_a_ohm)
        self.rc_b_ohm = float(rc_b_ohm)

        self._last_t = None
        self._debug_printed = False
        self._solver_failures = 0

        # Output buffers
        self.outputs[0] = 0.0  # Ia
        self.outputs[1] = 0.0  # Ib
        self.outputs[2] = cell_a.get_soc()
        self.outputs[3] = cell_b.get_soc()

        # Diagnostic buffers
        self.last_kcl_residual = 0.0
        self.last_kvl_residual_a = 0.0
        self.last_kvl_residual_b = 0.0
        self.last_wrapper_err = False

    def _solve_network(
        self,
        va: float,
        vb: float,
        ipack: float,
        x0: tuple[float, float, float],
    ) -> tuple[float, float, float]:
        """Solve [Ia, Ib, Vbus] via algebraic KCL/KVL constraints."""
        src_va = Constant(float(va))
        src_vb = Constant(float(vb))
        src_ip = Constant(float(ipack))

        def residual(x, u):
            ia, ib, vbus = x
            va_, vb_, ip_ = u
            return np.array([
                va_ - ia * self.rc_a_ohm - vbus,
                vb_ - ib * self.rc_b_ohm - vbus,
                ia + ib - ip_,
            ], dtype=float)

        ac = AlgebraicConstraint(func=residual, x0=list(x0))
        sim = Simulation(
            blocks=[src_va, src_vb, src_ip, ac],
            connections=[
                Connection(src_va[0], ac[0]),
                Connection(src_vb[0], ac[1]),
                Connection(src_ip[0], ac[2]),
            ],
            dt=0.1, log=False,
        )
        try:
            sim.run(duration=0.2, reset=True, adaptive=False)
            ia = float(ac.outputs[0])
            ib = float(ac.outputs[1])
            vbus = float(ac.outputs[2])
            return ia, ib, vbus
        except Exception as exc:
            self._solver_failures += 1
            raise RuntimeError(
                f"Network solver failure at Va={va:.3f}V, Vb={vb:.3f}V, Ipack={ipack:.3f}A: {exc}"
            ) from exc

    def update(self, t: float) -> float:
        """
        Update pack state via Sequence A coupling.

        Returns: always 0.0 (no explicit output from this function).
        """
        # Compute dt
        if self._last_t is None:
            dt = 0.0
        else:
            dt = float(t) - self._last_t
        self._last_t = float(t)

        ipack = float(self.inputs[0])

        # Step 1: Sample voltages at t_n (before solver, before cell update)
        va = float(self.cell_a.get_voltage())
        vb = float(self.cell_b.get_voltage())
        soc_a = float(self.cell_a.get_soc())
        soc_b = float(self.cell_b.get_soc())

        # Debug output on first update
        if not self._debug_printed:
            print(f"\n[SequenceAPackBlock] initialized at t={t:.2f}s")
            print(f"  Sequence A timing: sample → solve → apply → update")
            print(f"  Contact resistances: RcA={self.rc_a_ohm:.3f}Ω, RcB={self.rc_b_ohm:.3f}Ω")
            self._debug_printed = True

        # Step 2: Solve network from sampled voltages
        x0 = (0.0, 0.0, 0.5 * (va + vb))
        try:
            ia, ib, vbus = self._solve_network(va, vb, ipack, x0)
            wrapper_err = False
        except Exception as exc:
            print(f"[SequenceAPackBlock] solver error: {exc}")
            wrapper_err = True
            ia, ib, vbus = 0.0, 0.0, 0.5 * (va + vb)

        # Compute residuals for diagnostics
        kcl = (ia + ib) - ipack
        kvl_a = va - ia * self.rc_a_ohm - vbus
        kvl_b = vb - ib * self.rc_b_ohm - vbus

        self.last_kcl_residual = kcl
        self.last_kvl_residual_a = kvl_a
        self.last_kvl_residual_b = kvl_b
        self.last_wrapper_err = wrapper_err

        # Step 3 & 4: Apply currents and advance cells (only if dt > 0)
        if dt > 0:
            try:
                self.cell_a.update(ia, dt)
                self.cell_b.update(ib, dt)
            except Exception as exc:
                print(f"[SequenceAPackBlock] cell update error: {exc}")
                wrapper_err = True

        # Update output ports
        self.outputs[0] = ia
        self.outputs[1] = ib
        self.outputs[2] = self.cell_a.get_soc()
        self.outputs[3] = self.cell_b.get_soc()

        return 0.0
