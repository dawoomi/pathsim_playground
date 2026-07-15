from __future__ import annotations

from pathsim.blocks import Block

from cell_model import CellModel


class TrueParallelPackBlock(Block):
    """Minimal 2P true-parallel pack block with explicit branch resistances.

    Sign convention:
    - Positive branch current means discharge current from the cell into the pack.
    - Negative branch current means charging current into the cell.
    - During rest (Ipack = 0), if Va > Vb then Cell A should have positive current
      and Cell B should have negative current.
    """

    input_port_labels = {"pack_current": 0}
    output_port_labels = {
        "cellA_current": 0,
        "cellB_current": 1,
        "cellA_soc": 2,
        "cellB_soc": 3,
        "vbus": 4,
        "pack_current": 5,
        "cellA_voltage": 6,
        "cellB_voltage": 7,
        "soc_gap": 8,
    }

    def __init__(
        self,
        cell_a: CellModel,
        cell_b: CellModel,
        rc_a_ohm: float,
        rc_b_ohm: float,
        resistance_floor_ohm: float = 1e-9,
        warn_branch_current_a: float | None = 20.0,
        max_branch_current_a: float | None = None,
    ):
        super().__init__()

        self.cell_a = cell_a
        self.cell_b = cell_b
        self.rc_a_ohm = float(rc_a_ohm)
        self.rc_b_ohm = float(rc_b_ohm)
        self.resistance_floor_ohm = max(float(resistance_floor_ohm), 1e-12)
        self.warn_branch_current_a = None if warn_branch_current_a is None else abs(float(warn_branch_current_a))
        self.max_branch_current_a = None if max_branch_current_a is None else abs(float(max_branch_current_a))
        self._last_t = None
        self._warned_current = False
        self.warning_event_count = 0
        self.clamp_event_count = 0
        self.history: list[dict[str, float | bool]] = []

        if self.rc_a_ohm <= 0.0:
            raise ValueError("rc_a_ohm must be > 0")
        if self.rc_b_ohm <= 0.0:
            raise ValueError("rc_b_ohm must be > 0")
        if self.rc_a_ohm + self.rc_b_ohm < self.resistance_floor_ohm:
            raise ValueError("rc_a_ohm + rc_b_ohm must be above resistance_floor_ohm")
        if self.max_branch_current_a is not None and self.max_branch_current_a <= 0.0:
            raise ValueError("max_branch_current_a must be > 0 when provided")

        self.last_cell_a_current_a = 0.0
        self.last_cell_b_current_a = 0.0
        self.last_pack_current_a = 0.0
        self.last_cell_a_voltage_v = float(self.cell_a.get_voltage())
        self.last_cell_b_voltage_v = float(self.cell_b.get_voltage())
        self.last_bus_voltage_v = 0.0
        self.last_branch_sum_mismatch_a = 0.0
        self.last_max_equation_residual_v = 0.0

        self.outputs[0] = 0.0
        self.outputs[1] = 0.0
        self.outputs[2] = self.cell_a.get_soc()
        self.outputs[3] = self.cell_b.get_soc()
        self.outputs[4] = 0.0
        self.outputs[5] = 0.0
        self.outputs[6] = self.last_cell_a_voltage_v
        self.outputs[7] = self.last_cell_b_voltage_v
        self.outputs[8] = self.outputs[2] - self.outputs[3]

    def _apply_current_clamp(self, i_pack: float, i_a: float) -> tuple[float, float, bool]:
        if self.max_branch_current_a is None:
            i_b = i_pack - i_a
            return i_a, i_b, False

        limit = float(self.max_branch_current_a)
        lower = max(-limit, i_pack - limit)
        upper = min(limit, i_pack + limit)
        if lower > upper:
            raise ValueError("Infeasible current clamp bounds for the requested pack current")

        i_a_clamped = min(max(i_a, lower), upper)
        i_b_clamped = i_pack - i_a_clamped
        return i_a_clamped, i_b_clamped, abs(i_a_clamped - i_a) > 1e-15

    def _record_outputs(
        self,
        i_pack: float,
        i_a: float,
        i_b: float,
        va_v: float,
        vb_v: float,
        vbus_v: float,
        t_s: float,
        clamped: bool,
    ) -> None:
        soc_a = float(self.cell_a.get_soc())
        soc_b = float(self.cell_b.get_soc())

        self.last_pack_current_a = float(i_pack)
        self.last_cell_a_current_a = float(i_a)
        self.last_cell_b_current_a = float(i_b)
        self.last_cell_a_voltage_v = float(va_v)
        self.last_cell_b_voltage_v = float(vb_v)
        self.last_bus_voltage_v = float(vbus_v)
        self.last_branch_sum_mismatch_a = float((i_a + i_b) - i_pack)

        residual_a = abs(va_v - i_a * self.rc_a_ohm - vbus_v)
        residual_b = abs(vb_v - i_b * self.rc_b_ohm - vbus_v)
        self.last_max_equation_residual_v = max(float(residual_a), float(residual_b))

        self.outputs[0] = float(i_a)
        self.outputs[1] = float(i_b)
        self.outputs[2] = soc_a
        self.outputs[3] = soc_b
        self.outputs[4] = float(vbus_v)
        self.outputs[5] = float(i_pack)
        self.outputs[6] = float(va_v)
        self.outputs[7] = float(vb_v)
        self.outputs[8] = soc_a - soc_b

        self.history.append(
            {
                "time_s": float(t_s),
                "i_pack_a": float(i_pack),
                "i_a_a": float(i_a),
                "i_b_a": float(i_b),
                "v_a_v": float(va_v),
                "v_b_v": float(vb_v),
                "v_bus_v": float(vbus_v),
                "soc_a_pct": float(soc_a),
                "soc_b_pct": float(soc_b),
                "soc_gap_pct": float(soc_a - soc_b),
                "kcl_residual_a": float((i_a + i_b) - i_pack),
                "bus_residual_a_v": float(va_v - i_a * self.rc_a_ohm - vbus_v),
                "bus_residual_b_v": float(vb_v - i_b * self.rc_b_ohm - vbus_v),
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
        va_v = float(self.cell_a.get_voltage())
        vb_v = float(self.cell_b.get_voltage())

        r_sum = self.rc_a_ohm + self.rc_b_ohm
        if r_sum < self.resistance_floor_ohm:
            raise ValueError("rc_a_ohm + rc_b_ohm fell below resistance_floor_ohm")

        i_a = (va_v - vb_v + i_pack * self.rc_b_ohm) / r_sum
        i_b = (vb_v - va_v + i_pack * self.rc_a_ohm) / r_sum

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
                        "[TrueParallelPackBlock] warning: branch current exceeded "
                        f"{self.warn_branch_current_a:.6f} A "
                        f"(i_a={i_a:.6f}, i_b={i_b:.6f}, va={va_v:.6f}, vb={vb_v:.6f})"
                    )
                    self._warned_current = True

        vbus_v = va_v - i_a * self.rc_a_ohm

        self.cell_a.update(i_a, dt)
        self.cell_b.update(i_b, dt)
        self._record_outputs(
            i_pack=i_pack,
            i_a=i_a,
            i_b=i_b,
            va_v=va_v,
            vb_v=vb_v,
            vbus_v=vbus_v,
            t_s=float(t),
            clamped=clamped,
        )

        return 0.0