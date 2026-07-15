from __future__ import annotations

from functools import lru_cache

from pathsim.blocks import Block

from cell_model import CellModel
from pybamm_cell_model import PyBaMMCellModel


class PhysicalParallelCouplingBlock(Block):
    """Minimal prototype for explicit OCV-based parallel coupling.

    This prototype is intentionally limited:
    - No aging behavior.
    - No production integration hooks.
    - eta terms are explicit state variables but default to zero unless supplied.

    Candidate formulation implemented per-step:
        OCV_A - eta_A - Ia * Rpath_A = Vbus
        OCV_B - eta_B - Ib * Rpath_B = Vbus
        Ia + Ib = Ipack

    Sign convention:
    - Positive branch current means discharge from cell to bus.
    - Negative branch current means charging current into cell.
    """

    input_port_labels = {"pack_current": 0}
    output_port_labels = {
        "branch_current_a": 0,
        "branch_current_b": 1,
        "soc_a": 2,
        "soc_b": 3,
        "bus_voltage": 4,
        "pack_current": 5,
        "terminal_voltage_a": 6,
        "terminal_voltage_b": 7,
        "ocv_a": 8,
        "ocv_b": 9,
        "eta_a": 10,
        "eta_b": 11,
    }

    def __init__(
        self,
        cell_a: CellModel,
        cell_b: CellModel,
        rpath_a_ohm: float,
        rpath_b_ohm: float,
        parameter_set: str = "Chen2020",
        resistance_floor_ohm: float = 1e-9,
        warn_branch_current_a: float | None = 20.0,
        max_branch_current_a: float | None = None,
    ):
        super().__init__()

        self.cell_a = cell_a
        self.cell_b = cell_b
        self.rpath_a_ohm = float(rpath_a_ohm)
        self.rpath_b_ohm = float(rpath_b_ohm)
        self.parameter_set = str(parameter_set)
        self.resistance_floor_ohm = max(float(resistance_floor_ohm), 1e-12)
        self.warn_branch_current_a = None if warn_branch_current_a is None else abs(float(warn_branch_current_a))
        self.max_branch_current_a = None if max_branch_current_a is None else abs(float(max_branch_current_a))

        if self.rpath_a_ohm <= 0.0:
            raise ValueError("rpath_a_ohm must be > 0")
        if self.rpath_b_ohm <= 0.0:
            raise ValueError("rpath_b_ohm must be > 0")
        if self.rpath_a_ohm + self.rpath_b_ohm < self.resistance_floor_ohm:
            raise ValueError("rpath_a_ohm + rpath_b_ohm must be above resistance_floor_ohm")

        self._last_t = None
        self.warning_event_count = 0
        self.clamp_event_count = 0
        self._warned_current = False

        self.last_pack_current_a = 0.0
        self.last_branch_current_a_a = 0.0
        self.last_branch_current_b_a = 0.0
        self.last_bus_voltage_v = 0.0
        self.last_terminal_a_v = float(self.cell_a.get_voltage())
        self.last_terminal_b_v = float(self.cell_b.get_voltage())
        self.last_ocv_a_v = float(self.last_terminal_a_v)
        self.last_ocv_b_v = float(self.last_terminal_b_v)
        self.last_eta_a_v = 0.0
        self.last_eta_b_v = 0.0
        self.last_branch_sum_mismatch_a = 0.0
        self.last_max_equation_residual_v = 0.0

        self.history: list[dict[str, float | bool]] = []

        self.outputs[0] = 0.0
        self.outputs[1] = 0.0
        self.outputs[2] = float(self.cell_a.get_soc())
        self.outputs[3] = float(self.cell_b.get_soc())
        self.outputs[4] = 0.0
        self.outputs[5] = 0.0
        self.outputs[6] = self.last_terminal_a_v
        self.outputs[7] = self.last_terminal_b_v
        self.outputs[8] = self.last_ocv_a_v
        self.outputs[9] = self.last_ocv_b_v
        self.outputs[10] = self.last_eta_a_v
        self.outputs[11] = self.last_eta_b_v

    @staticmethod
    @lru_cache(maxsize=20000)
    def _estimate_ocv_cached(capacity_ah: float, soc_pct_rounded: float, parameter_set: str) -> float:
        probe = PyBaMMCellModel(
            capacity_ah=float(capacity_ah),
            initial_soc_pct=float(soc_pct_rounded),
            parameter_set=str(parameter_set),
        )
        return float(probe.get_voltage())

    def _estimate_ocv(self, cell: CellModel) -> float:
        soc = round(float(cell.get_soc()), 3)
        cap = round(float(cell.get_capacity()), 6)
        return float(self._estimate_ocv_cached(cap, soc, self.parameter_set))

    @staticmethod
    def _estimate_eta_placeholder() -> float:
        # Placeholder for Phase 1 prototype: explicit variable, zero model.
        return 0.0

    def _apply_current_clamp(self, i_pack: float, i_a: float) -> tuple[float, float, bool]:
        if self.max_branch_current_a is None:
            i_b = i_pack - i_a
            return i_a, i_b, False

        limit = float(self.max_branch_current_a)
        lower = max(-limit, i_pack - limit)
        upper = min(limit, i_pack + limit)
        if lower > upper:
            raise ValueError("Infeasible current clamp bounds for requested pack current")

        i_a_clamped = min(max(i_a, lower), upper)
        i_b_clamped = i_pack - i_a_clamped
        return i_a_clamped, i_b_clamped, abs(i_a_clamped - i_a) > 1e-15

    def _record_outputs(
        self,
        t_s: float,
        i_pack: float,
        i_a: float,
        i_b: float,
        vbus_v: float,
        terminal_a_v: float,
        terminal_b_v: float,
        ocv_a_v: float,
        ocv_b_v: float,
        eta_a_v: float,
        eta_b_v: float,
        clamped: bool,
    ) -> None:
        soc_a = float(self.cell_a.get_soc())
        soc_b = float(self.cell_b.get_soc())

        self.last_pack_current_a = float(i_pack)
        self.last_branch_current_a_a = float(i_a)
        self.last_branch_current_b_a = float(i_b)
        self.last_bus_voltage_v = float(vbus_v)
        self.last_terminal_a_v = float(terminal_a_v)
        self.last_terminal_b_v = float(terminal_b_v)
        self.last_ocv_a_v = float(ocv_a_v)
        self.last_ocv_b_v = float(ocv_b_v)
        self.last_eta_a_v = float(eta_a_v)
        self.last_eta_b_v = float(eta_b_v)

        self.last_branch_sum_mismatch_a = float((i_a + i_b) - i_pack)

        source_a_v = float(ocv_a_v - eta_a_v)
        source_b_v = float(ocv_b_v - eta_b_v)
        residual_a = abs(source_a_v - i_a * self.rpath_a_ohm - vbus_v)
        residual_b = abs(source_b_v - i_b * self.rpath_b_ohm - vbus_v)
        self.last_max_equation_residual_v = max(float(residual_a), float(residual_b))

        self.outputs[0] = float(i_a)
        self.outputs[1] = float(i_b)
        self.outputs[2] = float(soc_a)
        self.outputs[3] = float(soc_b)
        self.outputs[4] = float(vbus_v)
        self.outputs[5] = float(i_pack)
        self.outputs[6] = float(terminal_a_v)
        self.outputs[7] = float(terminal_b_v)
        self.outputs[8] = float(ocv_a_v)
        self.outputs[9] = float(ocv_b_v)
        self.outputs[10] = float(eta_a_v)
        self.outputs[11] = float(eta_b_v)

        self.history.append(
            {
                "time_s": float(t_s),
                "i_pack_a": float(i_pack),
                "i_a_a": float(i_a),
                "i_b_a": float(i_b),
                "v_bus_v": float(vbus_v),
                "v_terminal_a_v": float(terminal_a_v),
                "v_terminal_b_v": float(terminal_b_v),
                "ocv_a_v": float(ocv_a_v),
                "ocv_b_v": float(ocv_b_v),
                "eta_a_v": float(eta_a_v),
                "eta_b_v": float(eta_b_v),
                "source_a_v": float(source_a_v),
                "source_b_v": float(source_b_v),
                "soc_a_pct": float(soc_a),
                "soc_b_pct": float(soc_b),
                "soc_gap_pct": float(soc_a - soc_b),
                "kcl_residual_a": float((i_a + i_b) - i_pack),
                "bus_residual_a_v": float(source_a_v - i_a * self.rpath_a_ohm - vbus_v),
                "bus_residual_b_v": float(source_b_v - i_b * self.rpath_b_ohm - vbus_v),
                "clamped": bool(clamped),
            }
        )

    def update(self, t: float) -> float:
        if self._last_t is None:
            dt = 0.0
        else:
            dt = float(t) - self._last_t
        self._last_t = float(t)

        i_pack = float(self.inputs[0])

        terminal_a_v = float(self.cell_a.get_voltage())
        terminal_b_v = float(self.cell_b.get_voltage())

        ocv_a_v = float(self._estimate_ocv(self.cell_a))
        ocv_b_v = float(self._estimate_ocv(self.cell_b))

        eta_a_v = float(self._estimate_eta_placeholder())
        eta_b_v = float(self._estimate_eta_placeholder())

        source_a_v = ocv_a_v - eta_a_v
        source_b_v = ocv_b_v - eta_b_v

        r_sum = self.rpath_a_ohm + self.rpath_b_ohm
        if r_sum < self.resistance_floor_ohm:
            raise ValueError("rpath_a_ohm + rpath_b_ohm fell below resistance_floor_ohm")

        i_a = (source_a_v - source_b_v + i_pack * self.rpath_b_ohm) / r_sum
        i_b = (source_b_v - source_a_v + i_pack * self.rpath_a_ohm) / r_sum

        clamped = False
        if self.max_branch_current_a is not None:
            i_a, i_b, clamped = self._apply_current_clamp(i_pack, i_a)
            if clamped:
                self.clamp_event_count += 1

        if self.warn_branch_current_a is not None:
            if abs(i_a) > self.warn_branch_current_a or abs(i_b) > self.warn_branch_current_a:
                self.warning_event_count += 1
                if not self._warned_current:
                    print(
                        "[PhysicalParallelCouplingBlock] warning: branch current exceeded "
                        f"{self.warn_branch_current_a:.6f} A "
                        f"(i_a={i_a:.6f}, i_b={i_b:.6f}, source_a={source_a_v:.6f}, source_b={source_b_v:.6f})"
                    )
                    self._warned_current = True

        vbus_v = source_a_v - i_a * self.rpath_a_ohm

        self.cell_a.update(i_a, dt)
        self.cell_b.update(i_b, dt)

        self._record_outputs(
            t_s=float(t),
            i_pack=i_pack,
            i_a=i_a,
            i_b=i_b,
            vbus_v=vbus_v,
            terminal_a_v=terminal_a_v,
            terminal_b_v=terminal_b_v,
            ocv_a_v=ocv_a_v,
            ocv_b_v=ocv_b_v,
            eta_a_v=eta_a_v,
            eta_b_v=eta_b_v,
            clamped=clamped,
        )

        return 0.0
