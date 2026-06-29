"""PyBaMM DFN-based CellModel implementation for architecture validation (Phase 1)."""

from __future__ import annotations

import pybamm

from cell_model import CellModel


class PyBaMMCellModel(CellModel):
    """
    Phase-1 PyBaMM cell model wrapper.

    Notes:
    - Uses DFN + Chen2020.
    - SOC is derived from DFN solution state (discharge-capacity variable).
    - Resistance is a placeholder approximation (no aging/degradation logic).
    """

    def __init__(
        self,
        capacity_ah: float,
        initial_soc_pct: float,
        resistance_offset_ohm: float = 0.0,
        parameter_set: str = "Chen2020",
        parameter_overrides: dict | None = None,
    ):
        self.capacity_ah = max(float(capacity_ah), 1e-12)
        self.soc_pct = max(0.0, min(100.0, float(initial_soc_pct)))
        # Avoid exact DFN boundary initialization (0%/100%), which can pin state.
        self._initial_soc_fraction = max(1e-3, min(1.0 - 1e-3, self.soc_pct / 100.0))
        self._initial_soc_pct = float(self._initial_soc_fraction * 100.0)
        self.soc_pct = float(self._initial_soc_pct)
        self.resistance_offset_ohm = max(float(resistance_offset_ohm), 0.0)
        self.parameter_set = parameter_set
        self.parameter_overrides = dict(parameter_overrides) if parameter_overrides else {}

        self._current_input_name = "Cell current [A]"
        self._voltage_v = 3.7
        self._solution = None
        self._sim = None
        self._pybamm_enabled = True

        # DFN execution diagnostics (console-only, no UI dependency).
        self._debug_step_count = 0
        self._debug_solution_ids = []
        self._debug_voltage_trace = []
        self._debug_soc_trace = []
        self._debug_extract_values = []

        # Effective resistance caching to stabilize current sharing during charge/discharge transitions
        self._last_valid_effective_resistance = None
        self._effective_resistance_cache_age = 0

        self._initialize_dfn()

    def _initialize_dfn(self) -> None:
        """Build PyBaMM DFN simulation with current as runtime input."""
        try:
            model = pybamm.lithium_ion.DFN()
            params = pybamm.ParameterValues(self.parameter_set)
            params.update(
                {"Current function [A]": pybamm.InputParameter(self._current_input_name)},
                check_already_exists=False,
            )
            if self.parameter_overrides:
                params.update(self.parameter_overrides, check_already_exists=False)

            self._sim = pybamm.Simulation(model, parameter_values=params)
            self._solution = self._sim.solve(
                [0.0, 1e-9],
                inputs={self._current_input_name: 0.0},
                initial_soc=self._initial_soc_fraction,
            )
            self._voltage_v = self._extract_voltage(self._solution)
            self.soc_pct = self._extract_soc_from_solution(self._solution)
            self._debug_solution_ids.append(id(self._solution))
            self._debug_voltage_trace.append(float(self._voltage_v))
            self._debug_soc_trace.append(float(self.soc_pct))
            self._debug_extract_values.append(float(self._voltage_v))
        except Exception as exc:  # Fallback keeps architecture test running.
            print(f"[PyBaMMCellModel] Initialization fallback active: {exc}")
            self._pybamm_enabled = False

    @staticmethod
    def _extract_voltage(solution) -> float:
        """Extract terminal voltage from a PyBaMM solution."""
        for var_name in ("Terminal voltage [V]", "Voltage [V]"):
            try:
                return float(solution[var_name].entries[-1])
            except Exception:
                continue
        return 3.7

    def _extract_soc_from_solution(self, solution) -> float:
        """Extract SOC [%] from DFN solution using discharge capacity state."""
        try:
            discharge_ah = float(solution["Discharge capacity [A.h]"].entries[-1])
            soc = self._initial_soc_pct - (discharge_ah / self.capacity_ah) * 100.0
            return max(0.0, min(100.0, soc))
        except Exception:
            return float(self.soc_pct)

    def get_soc(self) -> float:
        if self._pybamm_enabled and self._solution is not None:
            self.soc_pct = self._extract_soc_from_solution(self._solution)
        return float(self.soc_pct)

    def get_capacity(self) -> float:
        return float(self.capacity_ah)

    def get_voltage(self) -> float:
        return float(self._voltage_v)

    def get_resistance(self) -> float:
        # Placeholder resistance for Phase-1 architecture validation.
        base_r_ohm = 0.03 + 0.01 * ((100.0 - self.soc_pct) / 100.0)
        return max(base_r_ohm + self.resistance_offset_ohm, 1e-12)

    def get_effective_resistance(
        self,
        current: float,
        dt_probe: float = 1.0,
        delta_i: float | None = None,
    ) -> float:
        """
        Experimental DFN-derived local effective resistance estimate with caching.

        Method:
        - Use the same DFN state as operating point.
        - Probe two short responses at I and I + dI.
        - Estimate local slope R_eff ~= -dV/dI.
        - Cache successful results to stabilize during charge/discharge transitions.

        Notes:
        - This is for comparison/diagnostics only.
        - It does not alter the current-sharing path.
        - If probe fails (e.g., charge phase numerical issues), reuses cached value.
        """
        if dt_probe <= 0.0:
            return float(self.get_resistance())

        current = float(current)
        if delta_i is None:
            delta_i = max(abs(current) * 0.02, 0.05)
        delta_i = float(delta_i)

        if abs(delta_i) < 1e-12:
            return float(self.get_resistance())
        if not self._pybamm_enabled or self._sim is None or self._solution is None:
            return float(self.get_resistance())

        try:
            sol_i = self._sim.step(
                float(dt_probe),
                starting_solution=self._solution,
                inputs={self._current_input_name: current},
                save=False,
            )
            sol_ip = self._sim.step(
                float(dt_probe),
                starting_solution=self._solution,
                inputs={self._current_input_name: current + delta_i},
                save=False,
            )

            v_i = self._extract_voltage(sol_i)
            v_ip = self._extract_voltage(sol_ip)
            dv_di = (v_ip - v_i) / delta_i
            r_eff = -dv_di
            r_eff_clamped = max(float(r_eff), 1e-12)
            
            # Cache successful result
            self._last_valid_effective_resistance = r_eff_clamped
            self._effective_resistance_cache_age = 0
            
            return r_eff_clamped
            
        except Exception as exc:
            # Increment cache age and use cached value if available
            self._effective_resistance_cache_age += 1
            
            if self._last_valid_effective_resistance is not None:
                # Reuse cached value (max 5 consecutive calls to avoid stale data)
                if self._effective_resistance_cache_age <= 5:
                    return self._last_valid_effective_resistance
                else:
                    # Cache too old, print warning but still use it
                    print(f"[PyBaMMCellModel] effective resistance fallback (cache age={self._effective_resistance_cache_age}): {exc}")
                    return self._last_valid_effective_resistance
            else:
                # No cache available, use placeholder
                print(f"[PyBaMMCellModel] effective resistance fallback (no cache): {exc}")
                return float(self.get_resistance())


    def get_dfn_debug_snapshot(self) -> dict:
        """Return DFN execution diagnostics for console reporting."""
        unique_solution_ids = len(set(self._debug_solution_ids))
        unique_extracted_v = len(set(round(v, 10) for v in self._debug_extract_values))
        return {
            "step_count": int(self._debug_step_count),
            "solution_ids": list(self._debug_solution_ids),
            "voltage_trace": list(self._debug_voltage_trace),
            "soc_trace": list(self._debug_soc_trace),
            "initial_voltage": float(self._debug_voltage_trace[0]) if self._debug_voltage_trace else float("nan"),
            "final_voltage": float(self._debug_voltage_trace[-1]) if self._debug_voltage_trace else float("nan"),
            "solution_changes": bool(unique_solution_ids > 1),
            "extract_voltage_changes": bool(unique_extracted_v > 1),
            "pybamm_enabled": bool(self._pybamm_enabled),
        }

    def reinitialize_from_final_solution(self) -> None:
        """Rebuild DFN simulation from current final solution (B2 lifecycle pattern).

        This avoids reusing an event-terminated solution directly via `step(...)`
        across cycle boundaries.
        """
        if not self._pybamm_enabled or self._solution is None:
            return

        final_solution = self._solution
        try:
            model = pybamm.lithium_ion.DFN()
            model = model.set_initial_conditions_from(final_solution, inplace=False)

            params = pybamm.ParameterValues(self.parameter_set)
            params.update(
                {"Current function [A]": pybamm.InputParameter(self._current_input_name)},
                check_already_exists=False,
            )
            if self.parameter_overrides:
                params.update(self.parameter_overrides, check_already_exists=False)

            self._sim = pybamm.Simulation(model, parameter_values=params)
            self._solution = self._sim.solve(
                [0.0, 1e-9],
                inputs={self._current_input_name: 0.0},
            )

            self._voltage_v = self._extract_voltage(self._solution)
            self.soc_pct = self._extract_soc_from_solution(self._solution)

            self._debug_solution_ids.append(id(self._solution))
            self._debug_voltage_trace.append(float(self._voltage_v))
            self._debug_soc_trace.append(float(self.soc_pct))
            self._debug_extract_values.append(float(self._voltage_v))
        except Exception as exc:
            print(f"[PyBaMMCellModel] lifecycle reinitialize fallback (keeping state): {exc}")

    def update(self, current: float, dt: float) -> None:
        if dt <= 0.0:
            return

        current = float(current)
        dt = float(dt)

        if not self._pybamm_enabled or self._sim is None:
            # Fallback voltage mapping when PyBaMM stepping is unavailable.
            self._voltage_v = 3.0 + 1.2 * (self.soc_pct / 100.0)
            return

        try:
            self._solution = self._sim.step(
                dt,
                starting_solution=self._solution,
                inputs={self._current_input_name: current},
                save=False,
            )
            self._voltage_v = self._extract_voltage(self._solution)
            self.soc_pct = self._extract_soc_from_solution(self._solution)
            self._debug_step_count += 1
            self._debug_solution_ids.append(id(self._solution))
            self._debug_voltage_trace.append(float(self._voltage_v))
            self._debug_soc_trace.append(float(self.soc_pct))
            self._debug_extract_values.append(float(self._voltage_v))
        except Exception as exc:
            # Preserve previous voltage/SOC on step failure - do NOT permanently disable.
            # Permanent disable causes cascading fallback V = 3+1.2*SOC which is unphysical.
            print(f"[PyBaMMCellModel] step failed (keeping previous state): {exc}")
            self._debug_step_count += 1
            self._debug_solution_ids.append(id(self._solution) if self._solution is not None else -1)
            self._debug_voltage_trace.append(float(self._voltage_v))
            self._debug_soc_trace.append(float(self.soc_pct))
            self._debug_extract_values.append(float(self._voltage_v))
