"""Cell model interface and lookup-table implementation for pack simulation."""

from __future__ import annotations

from abc import ABC, abstractmethod


class CellModel(ABC):
    """Abstract interface for all cell models used by ParallelPackBlock."""

    @abstractmethod
    def get_soc(self) -> float:
        """Return current state of charge [%]."""

    @abstractmethod
    def get_capacity(self) -> float:
        """Return capacity [Ah]."""

    @abstractmethod
    def get_voltage(self) -> float:
        """Return terminal or representative voltage [V]."""

    @abstractmethod
    def get_resistance(self) -> float:
        """Return effective resistance [Ohm]."""

    @abstractmethod
    def update(self, current: float, dt: float) -> None:
        """Advance cell state by dt [s] using current [A]."""


class LookupCellModel(CellModel):
    """
    Cell model using SOC-DCIR lookup + user offset resistance.

    Effective resistance:
        R_total = R_offset + interp_dcir(SOC)
    """

    def __init__(
        self,
        capacity_ah: float,
        initial_soc_pct: float,
        resistance_offset_ohm: float,
        soc_dcir_table,
        nominal_voltage_v: float = 3.7,
    ):
        self.capacity_ah = max(float(capacity_ah), 1e-12)
        self.soc_pct = max(0.0, min(100.0, float(initial_soc_pct)))
        self.resistance_offset_ohm = max(float(resistance_offset_ohm), 0.0)
        self.soc_dcir_table = list(soc_dcir_table) if soc_dcir_table else []
        self.nominal_voltage_v = float(nominal_voltage_v)

    @staticmethod
    def _interp_dcir(table, soc_pct: float) -> float:
        """Linearly interpolate DCIR [Ohm] from SOC-DCIR lookup table."""
        if not table:
            return 0.0

        points = sorted((float(x), float(y)) for x, y in table)
        s = max(0.0, min(100.0, float(soc_pct)))

        if s <= points[0][0]:
            return max(points[0][1], 1e-12)
        if s >= points[-1][0]:
            return max(points[-1][1], 1e-12)

        for i in range(1, len(points)):
            s0, r0 = points[i - 1]
            s1, r1 = points[i]
            if s <= s1:
                if abs(s1 - s0) < 1e-12:
                    return max(r1, 1e-12)
                ratio = (s - s0) / (s1 - s0)
                return max(r0 + ratio * (r1 - r0), 1e-12)

        return max(points[-1][1], 1e-12)

    def get_soc(self) -> float:
        return float(self.soc_pct)

    def get_capacity(self) -> float:
        return float(self.capacity_ah)

    def get_voltage(self) -> float:
        # Placeholder representative voltage for interface completeness.
        return float(self.nominal_voltage_v)

    def get_resistance(self) -> float:
        profile_dcir = self._interp_dcir(self.soc_dcir_table, self.soc_pct)
        return max(self.resistance_offset_ohm + profile_dcir, 1e-12)

    def update(self, current: float, dt: float) -> None:
        if dt <= 0.0:
            return
        self.soc_pct -= (float(current) * float(dt) / self.capacity_ah / 3600.0) * 100.0
        self.soc_pct = max(0.0, min(100.0, self.soc_pct))
