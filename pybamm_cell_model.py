"""PyBaMM DFN-based CellModel implementation for architecture validation (Phase 1)."""

from __future__ import annotations

from copy import deepcopy
import math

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
        model_options: dict | None = None,
        model_config: dict | None = None,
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
        self.model_options = dict(model_options) if model_options else {}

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

        # Adaptive SOC-band caching (provisional — re-evaluate after aged-cell simulations).
        # Policy derived from fresh-cell R(SOC) characterisation:
        #   SOC  0–10% : 0.5% band  (fast-changing region near empty)
        #   SOC 10–90% : 2.0% band  (slow-changing plateau)
        #   SOC 90–100%: 0.5% band  (fast-changing region near full)
        self._reff_cache_soc: float | None = None   # SOC at which cache was last filled
        self._reff_cache_current: float | None = None  # current direction at last fill

        # Canonical model configuration (single owner): identical config must be used
        # for initial DFN build and lifecycle reinitialized DFN build.
        self._canonical_model_config = self._build_canonical_model_config(model_config)
        self.parameter_set = self._canonical_model_config["parameter_set"]
        self.parameter_overrides = dict(self._canonical_model_config["parameter_overrides"])
        self.model_options = dict(self._canonical_model_config["model_options"])
        self._current_input_name = self._canonical_model_config["current_input_name"]

        self._initialize_dfn()

    def _build_canonical_model_config(self, model_config: dict | None) -> dict:
        """Create immutable-equivalent canonical config for all DFN (re)builds."""
        default_config = {
            "model_family": "lithium_ion.DFN",
            "model_options": dict(self.model_options),
            "parameter_set": str(self.parameter_set),
            "parameter_overrides": dict(self.parameter_overrides),
            "current_input_name": str(self._current_input_name),
            "config_version": "v1",
        }
        if not model_config:
            return default_config

        cfg = deepcopy(model_config)
        for key, value in default_config.items():
            cfg.setdefault(key, value)

        cfg["model_options"] = dict(cfg.get("model_options") or {})
        cfg["parameter_overrides"] = dict(cfg.get("parameter_overrides") or {})
        cfg["parameter_set"] = str(cfg.get("parameter_set"))
        cfg["current_input_name"] = str(cfg.get("current_input_name"))
        cfg["model_family"] = str(cfg.get("model_family"))
        return cfg

    def _build_simulation(self, initial_soc: float | None, final_solution=None) -> None:
        """Build a DFN simulation from canonical config for init and reinit paths."""
        config = self._canonical_model_config
        options = dict(config.get("model_options") or {})

        if options:
            model = pybamm.lithium_ion.DFN(options=options)
        else:
            model = pybamm.lithium_ion.DFN()

        if final_solution is not None:
            model = model.set_initial_conditions_from(final_solution, inplace=False)

        params = pybamm.ParameterValues(config["parameter_set"])
        params.update(
            {"Current function [A]": pybamm.InputParameter(config["current_input_name"])},
            check_already_exists=False,
        )
        if config["parameter_overrides"]:
            params.update(config["parameter_overrides"], check_already_exists=False)

        self._sim = pybamm.Simulation(model, parameter_values=params)

        solve_kwargs = {
            "inputs": {config["current_input_name"]: 0.0},
        }
        if initial_soc is not None:
            solve_kwargs["initial_soc"] = initial_soc

        self._solution = self._sim.solve([0.0, 1e-9], **solve_kwargs)
        self._voltage_v = self._extract_voltage(self._solution)
        self.soc_pct = self._extract_soc_from_solution(self._solution)
        self._debug_solution_ids.append(id(self._solution))
        self._debug_voltage_trace.append(float(self._voltage_v))
        self._debug_soc_trace.append(float(self.soc_pct))
        self._debug_extract_values.append(float(self._voltage_v))

    def _initialize_dfn(self) -> None:
        """Build PyBaMM DFN simulation with current as runtime input."""
        try:
            self._build_simulation(initial_soc=self._initial_soc_fraction, final_solution=None)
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

    @staticmethod
    def _reff_band_threshold(soc_pct: float) -> float:
        """Return SOC-band width [%] that triggers a resistance re-estimation.

        Policy (provisional — re-evaluate with aged-cell simulations):
          SOC  0–10% : 0.5%   fast-changing empty region
          SOC 10–90% : 2.0%   slow plateau
          SOC 90–100%: 0.5%   fast-changing full region
        """
        if soc_pct < 10.0 or soc_pct > 90.0:
            return 0.5
        return 2.0

    def _reff_cache_stale(self, current: float) -> bool:
        """Return True when the cached value should be discarded and recomputed."""
        if self._last_valid_effective_resistance is None:
            return True
        if self._reff_cache_soc is None:
            return True
        # Invalidate on current-direction change (discharge <-> charge)
        if self._reff_cache_current is not None:
            cached_sign = 1 if self._reff_cache_current >= 0 else -1
            current_sign = 1 if current >= 0 else -1
            if cached_sign != current_sign:
                return True
        delta_soc = abs(self.soc_pct - self._reff_cache_soc)
        threshold = self._reff_band_threshold(self.soc_pct)
        return delta_soc >= threshold

    def get_effective_resistance(
        self,
        current: float,
        dt_probe: float = 1.0,
        delta_i: float | None = None,
    ) -> float:
        """
        DFN-derived local effective resistance with adaptive SOC-band caching.

        Method:
        - Probe two short DFN responses at I and I+dI; estimate R = -dV/dI.
        - Skip the probe and return cached value when SOC has moved less than the
          band threshold for the current SOC region (see _reff_band_threshold).
        - Cache is always invalidated on current-direction reversal.

        Cache policy (provisional — re-evaluate with aged-cell simulations):
          SOC  0–10% : 0.5% band
          SOC 10–90% : 2.0% band
          SOC 90–100%: 0.5% band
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

        # --- SOC-band cache hit: skip DFN probe entirely ---
        if not self._reff_cache_stale(current):
            return float(self._last_valid_effective_resistance)

        # --- Cache miss: run DFN probe ---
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
            r_eff_clamped = max(float(-dv_di), 1e-12)

            # Store fresh result and record the SOC at which it was computed.
            self._last_valid_effective_resistance = r_eff_clamped
            self._reff_cache_soc = float(self.soc_pct)
            self._reff_cache_current = current
            self._effective_resistance_cache_age = 0

            return r_eff_clamped

        except Exception as exc:
            self._effective_resistance_cache_age += 1

            if self._last_valid_effective_resistance is not None:
                if self._effective_resistance_cache_age <= 5:
                    return self._last_valid_effective_resistance
                else:
                    print(f"[PyBaMMCellModel] effective resistance fallback "
                          f"(cache age={self._effective_resistance_cache_age}): {exc}")
                    return self._last_valid_effective_resistance
            else:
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

    def extract_solution_variable_diagnostics(self, variable_names: list[str]) -> dict[str, dict]:
        """Safely extract scalar initial/final/delta diagnostics from the solved DFN state."""
        diagnostics: dict[str, dict] = {}

        if not self._pybamm_enabled or self._solution is None or self._sim is None:
            reason = "PyBaMM solution unavailable for this cell instance"
            for name in variable_names:
                diagnostics[name] = {
                    "initial": None,
                    "final": None,
                    "delta": None,
                    "available": False,
                    "unavailable_reason": reason,
                }
            return diagnostics

        model = getattr(self._sim, "model", None)
        model_variables = getattr(model, "variables", None)
        if not isinstance(model_variables, dict):
            reason = "Model variables namespace unavailable"
            for name in variable_names:
                diagnostics[name] = {
                    "initial": None,
                    "final": None,
                    "delta": None,
                    "available": False,
                    "unavailable_reason": reason,
                }
            return diagnostics

        for name in variable_names:
            if name not in model_variables:
                diagnostics[name] = {
                    "initial": None,
                    "final": None,
                    "delta": None,
                    "available": False,
                    "unavailable_reason": "Variable not exposed by model.variables",
                }
                continue

            try:
                entries = self._solution[name].entries
            except Exception as exc:
                diagnostics[name] = {
                    "initial": None,
                    "final": None,
                    "delta": None,
                    "available": False,
                    "unavailable_reason": f"Read failed: {exc}",
                }
                continue

            try:
                initial = float(entries[0])
                final = float(entries[-1])
            except Exception:
                diagnostics[name] = {
                    "initial": None,
                    "final": None,
                    "delta": None,
                    "available": False,
                    "unavailable_reason": "Variable is not scalar-valued or cannot be converted to float",
                }
                continue

            if not math.isfinite(initial) or not math.isfinite(final):
                diagnostics[name] = {
                    "initial": None,
                    "final": None,
                    "delta": None,
                    "available": False,
                    "unavailable_reason": "Variable produced non-finite values",
                }
                continue

            diagnostics[name] = {
                "initial": initial,
                "final": final,
                "delta": final - initial,
                "available": True,
                "unavailable_reason": None,
            }

        return diagnostics

    @staticmethod
    def _extract_units_from_variable_name(variable_name: str) -> str | None:
        """Extract trailing unit token from PyBaMM variable label, if present."""
        if not isinstance(variable_name, str):
            return None
        if "[" not in variable_name or not variable_name.endswith("]"):
            return None
        unit_start = variable_name.rfind("[")
        if unit_start < 0:
            return None
        units = variable_name[unit_start + 1 : -1].strip()
        return units or None

    def search_solution_variable_diagnostics(self, search_terms: list[str]) -> dict[str, object]:
        """Search model.variables keys by keyword and return scalar diagnostics for matches."""
        terms = [str(t).strip().lower() for t in (search_terms or []) if str(t).strip()]
        if not terms:
            return {
                "search_terms": [],
                "matched_variable_count": 0,
                "matched_variables": {},
                "unavailable_reason": "No search terms provided",
            }

        if not self._pybamm_enabled or self._solution is None or self._sim is None:
            return {
                "search_terms": terms,
                "matched_variable_count": 0,
                "matched_variables": {},
                "unavailable_reason": "PyBaMM solution unavailable for this cell instance",
            }

        model = getattr(self._sim, "model", None)
        model_variables = getattr(model, "variables", None)
        if not isinstance(model_variables, dict):
            return {
                "search_terms": terms,
                "matched_variable_count": 0,
                "matched_variables": {},
                "unavailable_reason": "Model variables namespace unavailable",
            }

        matched_names = sorted(
            [
                name
                for name in model_variables.keys()
                if isinstance(name, str) and any(term in name.lower() for term in terms)
            ]
        )
        diagnostics = self.extract_solution_variable_diagnostics(matched_names)

        matched_payload: dict[str, dict] = {}
        for name in matched_names:
            base = diagnostics.get(name, {})
            matched_payload[name] = {
                "variable_name": name,
                "units": self._extract_units_from_variable_name(name),
                "initial": base.get("initial"),
                "final": base.get("final"),
                "delta": base.get("delta"),
                "available": bool(base.get("available")),
                "unavailable_reason": base.get("unavailable_reason"),
            }

        return {
            "search_terms": terms,
            "matched_variable_count": len(matched_names),
            "matched_variables": matched_payload,
            "unavailable_reason": None,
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
            self._build_simulation(initial_soc=None, final_solution=final_solution)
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
