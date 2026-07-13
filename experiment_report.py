"""Standardized experiment report generation for aging research platform.

Generates comprehensive reports on every simulation run including:
- Configuration summary
- Runtime statistics
- Capacity retention metrics
- Resistance growth metrics
- Voltage curve comparison
- Termination reason analysis
- Pass/Warning/Fail indicators

Reports serve as primary artifacts for experiment review and long-term comparison.
"""

from __future__ import annotations

import json
import math
from datetime import datetime
from pathlib import Path
from typing import Any

from simulation_engine import SimulationResult, SimulationConfig


CURRENT_SHARING_PROXY_LABEL = "SOC-based current-sharing resistance proxy [Ohm]"
EFFECTIVE_RESISTANCE_LABEL = "get_effective_resistance() [Ohm]"
CURRENT_SHARING_PROXY_DISCLAIMER = (
    "This resistance proxy is derived from SOC and used for current-sharing calculations. "
    "It is not a direct PyBaMM degradation-resistance metric."
)


def _safe_percent_change(initial: float | None, final: float | None) -> float | None:
    """Calculate percent change, handling zero/near-zero initial values and None."""
    if initial is None or final is None:
        return None
    if abs(float(initial)) < 1e-12:
        return 0.0
    return 100.0 * (float(final) - float(initial)) / float(initial)


def _parse_termination_reason(full_reason: str) -> str:
    """Extract clean termination reason from verbose cycle reason.
    
    Examples:
    'Cycle 2 (Charge): cv_taper_current: V_avg=4.200V ...' → 'cv_taper_current'
    'Cycle 1 (Discharge): Discharge end: at least one cell ...' → 'Voltage limit'
    """
    if not full_reason:
        return "Unknown"
    
    # Extract the middle part between colons if it exists
    parts = full_reason.split(":")
    if len(parts) >= 2:
        # Try to find the actual reason (usually 2nd or 3rd colon segment)
        candidate = parts[1].strip() if len(parts) > 1 else ""
        
        # Map common patterns
        if "cv_taper_current" in candidate.lower():
            return "CV Taper"
        if "cv_timeout" in candidate.lower():
            return "CV Timeout"
        if "voltage cutoff" in candidate.lower() or "voltage limit" in full_reason.lower():
            return "Voltage Limit"
        if "max cycle time" in candidate.lower():
            return "Max Cycle Time"
        
        # Try to clean up the candidate if it's not too long
        if len(candidate) < 50:
            return candidate.strip().replace(" (Discharge)", "").replace(" (Charge)", "")
    
    # Fallback: try to find known keywords in the full string
    reason_lower = full_reason.lower()
    if "voltage cutoff" in reason_lower or "at least one cell reached" in reason_lower:
        return "Voltage Limit"
    if "cv_taper" in reason_lower:
        return "CV Taper"
    if "timeout" in reason_lower:
        return "CV Timeout"
    
    return "Unknown"


def _fmt_float(value: float | None, fmt: str = ".1f", default: str = "N/A") -> str:
    """Safely format float value, returning default string if None."""
    if value is None:
        return default
    try:
        return f"{value:{fmt}}"
    except (TypeError, ValueError):
        return default


def _fmt_pct(value: float | None, fmt: str = ".1f", default: str = "N/A") -> str:
    """Safely format percentage value, returning default string if None."""
    if value is None:
        return default
    try:
        return f"{value:{fmt}}%"
    except (TypeError, ValueError):
        return default


class ExperimentReport:
    """Comprehensive experiment report for aging research."""

    def __init__(
        self,
        sim_result: SimulationResult,
        sim_config: SimulationConfig,
        pack_current: float,
        capacity_a_ah: float,
        capacity_b_ah: float,
        cell_model_backend: str,
        runtime_wall_s: float,
        experiment_name: str = "",
    ):
        """Initialize report from simulation result and config."""
        self.sim_result = sim_result
        self.sim_config = sim_config
        self.pack_current = float(pack_current)
        self.capacity_a_ah = float(capacity_a_ah)
        self.capacity_b_ah = float(capacity_b_ah)
        self.cell_model_backend = str(cell_model_backend)
        self.runtime_wall_s = float(runtime_wall_s)
        self.experiment_name = str(experiment_name).strip()
        self.generated_at = datetime.now().isoformat()
        
        # Try to load cycle summaries from artifact files if not already populated
        self._load_cycles_from_artifacts()

    def _load_cycles_from_artifacts(self) -> None:
        """Load cycle summaries from artifact JSON files if available."""
        # If already have cycle summaries, don't override
        if self.sim_result.cycle_summaries and self.sim_result.aging_summary:
            return
        
        # Try to find and load aging_summary.json from artifacts
        try:
            aging_json_path = self.sim_result.aging_artifacts.get("aging_summary_json")
            if not aging_json_path:
                return
            
            aging_json_path = Path(aging_json_path)
            if not aging_json_path.exists():
                return
            
            with open(aging_json_path, 'r') as f:
                data = json.load(f)

            aging_summary = data.get("aging_summary", {})
            if aging_summary and not self.sim_result.aging_summary:
                self.sim_result.aging_summary = aging_summary
            
            # Extract cycle_rows and populate sim_result.cycle_summaries
            cycle_rows = data.get("cycle_rows", [])
            if cycle_rows:
                self.sim_result.cycle_summaries = cycle_rows
        except Exception:
            # Silently fail if artifact loading doesn't work
            pass

    def _compute_capacity_retention(self) -> dict[str, Any]:
        """Compute capacity retention metrics from cycle summaries."""
        if not self.sim_result.cycle_summaries:
            return {
                "pack_fcc_initial_ah": None,
                "pack_fcc_final_ah": None,
                "capacity_retention_pct": None,
                "cell_a_retention_pct": None,
                "cell_b_retention_pct": None,
                "fcc_estimate_source": self.sim_result.aging_summary.get("fcc_estimate_source"),
                "soh_estimate_source": self.sim_result.aging_summary.get("soh_estimate_source"),
                "interpretation_note": self.sim_result.aging_summary.get("physical_soh_note"),
            }

        summaries = self.sim_result.cycle_summaries
        first_cycle = summaries[0]
        last_cycle = summaries[-1]

        # Use fcc_estimate fields from cycle summaries (same as CSV cycle_summary.csv)
        pack_fcc_initial = first_cycle.get("fcc_estimate_pack_ah") or (self.capacity_a_ah + self.capacity_b_ah)
        pack_fcc_final = last_cycle.get("fcc_estimate_pack_ah")

        cell_a_initial = first_cycle.get("fcc_estimate_a_ah") or self.capacity_a_ah
        cell_a_final = last_cycle.get("fcc_estimate_a_ah")
        cell_b_initial = first_cycle.get("fcc_estimate_b_ah") or self.capacity_b_ah
        cell_b_final = last_cycle.get("fcc_estimate_b_ah")

        return {
            "pack_fcc_initial_ah": pack_fcc_initial,
            "pack_fcc_final_ah": pack_fcc_final,
            "capacity_retention_pct": (
                100.0 * pack_fcc_final / pack_fcc_initial
                if pack_fcc_final and pack_fcc_initial and pack_fcc_initial > 0
                else None
            ),
            "cell_a_retention_pct": (
                100.0 * cell_a_final / cell_a_initial
                if cell_a_final and cell_a_initial and cell_a_initial > 0
                else None
            ),
            "cell_b_retention_pct": (
                100.0 * cell_b_final / cell_b_initial
                if cell_b_final and cell_b_initial and cell_b_initial > 0
                else None
            ),
            "fcc_estimate_source": last_cycle.get("fcc_estimate_source") or self.sim_result.aging_summary.get("fcc_estimate_source"),
            "soh_estimate_source": last_cycle.get("soh_estimate_source") or self.sim_result.aging_summary.get("soh_estimate_source"),
            "interpretation_note": self.sim_result.aging_summary.get("physical_soh_note"),
        }

    def _get_degradation_diagnostics(self) -> dict[str, Any]:
        """Return degradation diagnostics extracted into aging_summary."""
        if not self.sim_result.aging_summary:
            return {"selected_variables": [], "cells": {}}
        diagnostics = self.sim_result.aging_summary.get("degradation_diagnostics")
        if isinstance(diagnostics, dict):
            return diagnostics
        return {"selected_variables": [], "cells": {}}

    def _get_pybamm_variable_availability_report(self) -> dict[str, Any]:
        """Return keyword-based PyBaMM variable availability report from aging summary."""
        if not self.sim_result.aging_summary:
            return {"search_terms": [], "cells": {}}
        payload = self.sim_result.aging_summary.get("pybamm_variable_availability_report")
        if isinstance(payload, dict):
            return payload
        return {"search_terms": [], "cells": {}}

    def _get_metric_validity(self) -> dict[str, Any]:
        """Return explicit validity contract for aging-related metrics.

        This keeps nominal-derived placeholders and model-derived proxies clearly
        separated from future physical FCC/SOH definitions.
        """
        aging = self.sim_result.aging_summary or {}
        fcc_source = aging.get("fcc_estimate_source")
        soh_source = aging.get("soh_estimate_source")
        physical_soh_available = aging.get("physical_soh_tracking_available")
        physical_soh_note = aging.get("physical_soh_note")
        resistance_note = aging.get("resistance_variable_note")
        return {
            "nominal_capacity_definition": "Static configured nameplate/reference capacity used for placeholder FCC/SOH reporting.",
            "throughput_capacity_definition": "PyBaMM cumulative throughput diagnostic used for observability and trend checks, not physical FCC.",
            "degradation_diagnostics_definition": "PyBaMM model variables queried for LLI/LAM/SEI/resistance observability.",
            "resistance_proxy_definition": (
                f"{CURRENT_SHARING_PROXY_LABEL}. {CURRENT_SHARING_PROXY_DISCLAIMER}"
            ),
            "diagnostic_resistance_note": resistance_note,
            "physical_fcc_candidate_definition": "Not yet implemented. Requires validated degradation-aware or measured full-capacity definition.",
            "physical_soh_definition": "Unavailable until a validated physical FCC definition exists.",
            "fcc_estimate_source": fcc_source,
            "soh_estimate_source": soh_source,
            "nominal_placeholder_only": True,
            "physical_soh_available": physical_soh_available,
            "physical_soh_note": physical_soh_note,
            "reporting_rule": "Nominal-derived FCC/SOH placeholders must never be presented as physical degradation SOH.",
        }

    def _build_rest_diagnostics(self) -> dict[str, Any]:
        """Summarize per-rest interval diagnostics captured by simulation engine."""
        intervals = getattr(self.sim_result, "rest_intervals", None)
        if not isinstance(intervals, list) or not intervals:
            return {
                "count": 0,
                "total_rest_time_s": 0.0,
                "max_abs_voltage_delta_before_rest_v": None,
                "max_abs_voltage_delta_after_rest_v": None,
                "max_abs_voltage_delta_during_rest_v": None,
                "intervals": [],
            }

        normalized_intervals: list[dict[str, Any]] = []
        total_rest_time_s = 0.0
        max_abs_before = 0.0
        max_abs_after = 0.0
        max_abs_during = 0.0

        for row in intervals:
            if not isinstance(row, dict):
                continue

            rest_duration = row.get("rest_duration_s_actual")
            if isinstance(rest_duration, (int, float)):
                total_rest_time_s += float(rest_duration)

            dv_before = row.get("cell_voltage_delta_before_rest_v")
            dv_after = row.get("cell_voltage_delta_after_rest_v")
            dv_during = row.get("max_abs_cell_voltage_delta_during_rest_v")
            if isinstance(dv_before, (int, float)):
                max_abs_before = max(max_abs_before, abs(float(dv_before)))
            if isinstance(dv_after, (int, float)):
                max_abs_after = max(max_abs_after, abs(float(dv_after)))
            if isinstance(dv_during, (int, float)):
                max_abs_during = max(max_abs_during, abs(float(dv_during)))

            normalized_intervals.append(
                {
                    "event_cycle_index": row.get("event_cycle_index"),
                    "event_direction": row.get("event_direction"),
                    "rest_begin_time_s": row.get("rest_begin_time_s"),
                    "rest_end_time_s": row.get("rest_end_time_s"),
                    "rest_duration_s_actual": row.get("rest_duration_s_actual"),
                    "cell_a_voltage_before_rest_v": row.get("cell_a_voltage_before_rest_v"),
                    "cell_b_voltage_before_rest_v": row.get("cell_b_voltage_before_rest_v"),
                    "cell_a_voltage_after_rest_v": row.get("cell_a_voltage_after_rest_v"),
                    "cell_b_voltage_after_rest_v": row.get("cell_b_voltage_after_rest_v"),
                    "cell_voltage_delta_before_rest_v": row.get("cell_voltage_delta_before_rest_v"),
                    "cell_voltage_delta_after_rest_v": row.get("cell_voltage_delta_after_rest_v"),
                    "max_abs_cell_voltage_delta_during_rest_v": row.get("max_abs_cell_voltage_delta_during_rest_v"),
                    "cell_a_current_after_rest_a": row.get("cell_a_current_after_rest_a"),
                    "cell_b_current_after_rest_a": row.get("cell_b_current_after_rest_a"),
                    "pack_current_after_rest_a": row.get("pack_current_after_rest_a"),
                    "max_abs_pack_current_during_rest_a": row.get("max_abs_pack_current_during_rest_a"),
                    "soc_divergence_before_rest_pct": row.get("soc_divergence_before_rest_pct"),
                    "soc_divergence_after_rest_pct": row.get("soc_divergence_after_rest_pct"),
                }
            )

        return {
            "count": len(normalized_intervals),
            "total_rest_time_s": total_rest_time_s,
            "max_abs_voltage_delta_before_rest_v": max_abs_before,
            "max_abs_voltage_delta_after_rest_v": max_abs_after,
            "max_abs_voltage_delta_during_rest_v": max_abs_during,
            "intervals": normalized_intervals,
        }

    def _compute_resistance_growth(self) -> dict[str, Any]:
        """Compute resistance growth metrics from cycle summaries."""
        if not self.sim_result.cycle_summaries or not self.sim_result.aging_summary:
            return {
                "cell_a_r_initial_mohm": None,
                "cell_a_r_final_mohm": None,
                "cell_a_r_growth_pct": None,
                "cell_b_r_initial_mohm": None,
                "cell_b_r_final_mohm": None,
                "cell_b_r_growth_pct": None,
            }

        aging = self.sim_result.aging_summary
        summaries = self.sim_result.cycle_summaries

        cell_a_r_initial = aging.get("cell_a_r_initial_mohm")
        cell_a_r_final = aging.get("cell_a_r_final_mohm")
        cell_b_r_initial = aging.get("cell_b_r_initial_mohm")
        cell_b_r_final = aging.get("cell_b_r_final_mohm")

        return {
            "cell_a_r_initial_mohm": cell_a_r_initial,
            "cell_a_r_final_mohm": cell_a_r_final,
            "cell_a_r_growth_pct": (
                _safe_percent_change(cell_a_r_initial, cell_a_r_final)
                if cell_a_r_initial is not None and cell_a_r_final is not None
                else None
            ),
            "cell_b_r_initial_mohm": cell_b_r_initial,
            "cell_b_r_final_mohm": cell_b_r_final,
            "cell_b_r_growth_pct": (
                _safe_percent_change(cell_b_r_initial, cell_b_r_final)
                if cell_b_r_initial is not None and cell_b_r_final is not None
                else None
            ),
        }

    def _analyze_termination(self) -> dict[str, Any]:
        """Analyze termination reasons and identify warning flags."""
        stop_reason = self.sim_result.stop_reason or ""
        cycle_reasons = self.sim_result.cycle_reasons or []

        # Count termination types
        timeout_count = sum(1 for r in cycle_reasons if "cv_safety_timeout" in r.lower())
        taper_count = sum(1 for r in cycle_reasons if "cv_taper_current" in r.lower())
        voltage_count = sum(1 for r in cycle_reasons if "voltage" in r.lower())
        max_time_count = sum(1 for r in cycle_reasons if "max cycle time" in r.lower())

        cycles_complete = (
            self.sim_result.full_cycles_completed == self.sim_result.full_cycle_count_requested
        )

        return {
            "primary_reason": stop_reason.split("Last: ")[-1] if "Last:" in stop_reason else stop_reason,
            "cycles_complete": cycles_complete,
            "termination_cv_timeout_count": timeout_count,
            "termination_cv_taper_count": taper_count,
            "termination_voltage_count": voltage_count,
            "termination_max_cycle_time_count": max_time_count,
            "total_cycle_reasons_logged": len(cycle_reasons),
        }

    def get_full_cycle_soh_data(self) -> list[dict[str, Any]]:
        """Extract SOH (%) data for each Full Cycle (Charge event at end of cycle).
        
        Returns list of dicts with keys:
        - full_cycle_num: Full cycle number (1, 2, 3, ...)
        - soh_pack_pct: Pack SOH percentage
        - soh_a_pct: Cell A SOH percentage
        - soh_b_pct: Cell B SOH percentage
        """
        if not self.sim_result.cycle_summaries:
            return []
        
        cycles = self.sim_result.cycle_summaries
        soh_data = []
        
        # Group cycles into Full Cycles and extract SOH from Charge events
        full_cycle_num = 1
        i = 0
        while i < len(cycles):
            curr = cycles[i]
            curr_direction = curr.get("direction", "")
            next_cycle = cycles[i + 1] if i + 1 < len(cycles) else None
            next_direction = next_cycle.get("direction", "") if next_cycle else ""
            
            # Check if this is a full cycle pair
            if curr_direction in ["Discharge", "Charge"] and next_direction in ["Discharge", "Charge"] and curr_direction != next_direction:
                charge = next_cycle if curr_direction == "Discharge" else curr
                
                # Extract SOH from charge event
                soh_pack = charge.get("soh_pack_pct")
                soh_a = charge.get("soh_a_pct")
                soh_b = charge.get("soh_b_pct")
                
                soh_data.append({
                    "full_cycle_num": full_cycle_num,
                    "soh_pack_pct": soh_pack,
                    "soh_a_pct": soh_a,
                    "soh_b_pct": soh_b,
                })
                
                full_cycle_num += 1
                i += 2
            else:
                i += 1
        
        return soh_data

    def _determine_status(self) -> dict[str, Any]:
        """Determine Pass/Warning/Fail status indicators."""
        cap_ret = self._compute_capacity_retention()
        res_growth = self._compute_resistance_growth()
        term = self._analyze_termination()

        status = "PASS"
        warnings = []
        failures = []

        # Check capacity retention
        cap_ret_pct = cap_ret.get("capacity_retention_pct")
        if cap_ret_pct is not None:
            if cap_ret_pct < 80.0:
                failures.append(f"Capacity retention {cap_ret_pct:.1f}% < 80%")
                status = "FAIL"
            elif cap_ret_pct < 90.0:
                warnings.append(f"Capacity retention {cap_ret_pct:.1f}% < 90%")
                if status == "PASS":
                    status = "WARNING"

        # Check resistance growth
        r_growth_pct_a = res_growth.get("cell_a_r_growth_pct")
        r_growth_pct_b = res_growth.get("cell_b_r_growth_pct")
        for idx, r_growth in enumerate([r_growth_pct_a, r_growth_pct_b], 1):
            if r_growth is not None:
                if r_growth > 50.0:
                    failures.append(f"Cell {chr(64+idx)} resistance growth {r_growth:.1f}% > 50%")
                    status = "FAIL"
                elif r_growth > 30.0:
                    warnings.append(f"Cell {chr(64+idx)} resistance growth {r_growth:.1f}% > 30%")
                    if status == "PASS":
                        status = "WARNING"

        # Check completion
        if not term.get("cycles_complete"):
            warnings.append(
                f"Simulation incomplete: {self.sim_result.full_cycles_completed}/{self.sim_result.full_cycle_count_requested} cycles"
            )
            if status == "PASS":
                status = "WARNING"

        # Check for excessive timeouts
        timeout_count = term.get("termination_cv_timeout_count", 0)
        if timeout_count > 10:
            warnings.append(f"High CV timeout count ({timeout_count}): charge may be terminating prematurely")
            if status == "PASS":
                status = "WARNING"

        return {
            "overall_status": status,
            "warnings": warnings,
            "failures": failures,
        }

    def _get_main_kpi_rows(self) -> list[dict[str, Any]]:
        """Build full-cycle KPI rows with only Cycle/Capacity/SOH aging KPI fields."""
        if not self.sim_result.cycle_summaries:
            return []

        cycles = self.sim_result.cycle_summaries
        rows: list[dict[str, Any]] = []
        full_cycle_num = 1
        i = 0
        while i < len(cycles):
            curr = cycles[i]
            nxt = cycles[i + 1] if i + 1 < len(cycles) else None
            curr_dir = curr.get("direction", "")
            nxt_dir = nxt.get("direction", "") if nxt else ""

            if curr_dir in ["Discharge", "Charge"] and nxt_dir in ["Discharge", "Charge"] and curr_dir != nxt_dir:
                charge = nxt if curr_dir == "Discharge" else curr
                rows.append(
                    {
                        "cycle": full_cycle_num,
                        "capacity_ah": charge.get("fcc_estimate_pack_ah"),
                        "soh_pct": charge.get("soh_pack_pct"),
                    }
                )
                full_cycle_num += 1
                i += 2
            else:
                i += 1

        return rows

    def _get_current_sharing_proxy_rows(self) -> list[dict[str, Any]]:
        """Build full-cycle rows for current-sharing resistance diagnostics."""
        if not self.sim_result.cycle_summaries:
            return []

        cycles = self.sim_result.cycle_summaries
        rows: list[dict[str, Any]] = []
        full_cycle_num = 1
        i = 0
        while i < len(cycles):
            curr = cycles[i]
            nxt = cycles[i + 1] if i + 1 < len(cycles) else None
            curr_dir = curr.get("direction", "")
            nxt_dir = nxt.get("direction", "") if nxt else ""

            if curr_dir in ["Discharge", "Charge"] and nxt_dir in ["Discharge", "Charge"] and curr_dir != nxt_dir:
                charge = nxt if curr_dir == "Discharge" else curr
                rows.append(
                    {
                        "cycle": full_cycle_num,
                        "soc_based_current_sharing_resistance_proxy_ohm": charge.get("pack_get_resistance_ohm"),
                        "effective_resistance_ohm": charge.get("pack_get_effective_resistance_ohm"),
                    }
                )
                full_cycle_num += 1
                i += 2
            else:
                i += 1

        return rows

    def _compute_get_resistance_audit(self) -> dict[str, Any]:
        """Audit whether SOC-based current-sharing resistance proxy changes over cycles."""
        raw_first_event_value = None
        if self.sim_result.cycle_summaries:
            first_event = self.sim_result.cycle_summaries[0]
            raw_val = first_event.get("pack_get_resistance_ohm")
            if isinstance(raw_val, (int, float)):
                raw_first_event_value = float(raw_val)

        rows = self._get_current_sharing_proxy_rows()
        values = [
            float(r["soc_based_current_sharing_resistance_proxy_ohm"])
            for r in rows
            if isinstance(r.get("soc_based_current_sharing_resistance_proxy_ohm"), (int, float))
        ]
        if not values:
            return {
                "available": False,
                "baseline_used": "first_valid_full_cycle_kpi",
                "raw_first_cycle_summary_ohm": raw_first_event_value,
                "first_valid_full_cycle_kpi_ohm": None,
                "final_full_cycle_kpi_ohm": None,
                "initial_ohm": None,
                "final_ohm": None,
                "delta_ohm": None,
                "delta_pct": None,
                "nondecreasing": None,
                "increasing": None,
                "note": "No get_resistance() KPI values available.",
            }

        initial = values[0]
        final = values[-1]
        delta = final - initial
        delta_pct = None if abs(initial) <= 1e-12 else (delta / initial) * 100.0
        nondecreasing = all(values[i + 1] >= values[i] - 1e-12 for i in range(len(values) - 1))
        increasing = final > initial + 1e-12

        mismatch_warning = None
        mismatch_detected = False
        if raw_first_event_value is not None:
            abs_diff = abs(raw_first_event_value - initial)
            rel_tol = max(1e-12, abs(initial) * 1e-3)  # 0.1% relative tolerance
            if abs_diff > rel_tol:
                mismatch_detected = True
                mismatch_warning = (
                    "Initial nominal/default resistance differs from first solved full-cycle resistance; "
                    "audit trend uses first valid full-cycle KPI baseline."
                )

        return {
            "available": True,
            "baseline_used": "first_valid_full_cycle_kpi",
            "raw_first_cycle_summary_ohm": raw_first_event_value,
            "first_valid_full_cycle_kpi_ohm": initial,
            "final_full_cycle_kpi_ohm": final,
            "initial_ohm": initial,
            "final_ohm": final,
            "delta_ohm": delta,
            "delta_pct": delta_pct,
            "nondecreasing": nondecreasing,
            "increasing": increasing,
            "cycle_count": len(values),
            "baseline_mismatch_detected": mismatch_detected,
            "baseline_mismatch_warning": mismatch_warning,
        }

    def _compute_get_effective_resistance_audit(self) -> dict[str, Any]:
        """Audit whether runtime get_effective_resistance() changes over cycles."""
        raw_first_event_value = None
        if self.sim_result.cycle_summaries:
            first_event = self.sim_result.cycle_summaries[0]
            raw_val = first_event.get("pack_get_effective_resistance_ohm")
            if isinstance(raw_val, (int, float)):
                raw_first_event_value = float(raw_val)

        rows = self._get_current_sharing_proxy_rows()
        values = [
            float(r["effective_resistance_ohm"])
            for r in rows
            if isinstance(r.get("effective_resistance_ohm"), (int, float))
        ]
        if not values:
            return {
                "available": False,
                "baseline_used": "first_valid_full_cycle_kpi",
                "raw_first_cycle_summary_ohm": raw_first_event_value,
                "first_valid_full_cycle_kpi_ohm": None,
                "final_full_cycle_kpi_ohm": None,
                "initial_ohm": None,
                "final_ohm": None,
                "delta_ohm": None,
                "delta_pct": None,
                "nondecreasing": None,
                "increasing": None,
                "note": "No get_effective_resistance() values available.",
            }

        initial = values[0]
        final = values[-1]
        delta = final - initial
        delta_pct = None if abs(initial) <= 1e-12 else (delta / initial) * 100.0
        nondecreasing = all(values[i + 1] >= values[i] - 1e-12 for i in range(len(values) - 1))
        increasing = final > initial + 1e-12

        mismatch_warning = None
        mismatch_detected = False
        if raw_first_event_value is not None:
            abs_diff = abs(raw_first_event_value - initial)
            rel_tol = max(1e-12, abs(initial) * 1e-3)
            if abs_diff > rel_tol:
                mismatch_detected = True
                mismatch_warning = (
                    "Initial event-level effective resistance differs from first full-cycle value; "
                    "audit trend uses first valid full-cycle KPI baseline."
                )

        return {
            "available": True,
            "baseline_used": "first_valid_full_cycle_kpi",
            "raw_first_cycle_summary_ohm": raw_first_event_value,
            "first_valid_full_cycle_kpi_ohm": initial,
            "final_full_cycle_kpi_ohm": final,
            "initial_ohm": initial,
            "final_ohm": final,
            "delta_ohm": delta,
            "delta_pct": delta_pct,
            "nondecreasing": nondecreasing,
            "increasing": increasing,
            "cycle_count": len(values),
            "baseline_mismatch_detected": mismatch_detected,
            "baseline_mismatch_warning": mismatch_warning,
        }

    def to_dict(self) -> dict[str, Any]:
        """Convert report to structured dictionary."""
        cap_ret = self._compute_capacity_retention()
        res_growth = self._compute_resistance_growth()
        term = self._analyze_termination()
        status_info = self._determine_status()
        degradation_diagnostics = self._get_degradation_diagnostics()
        pybamm_variable_availability = self._get_pybamm_variable_availability_report()
        metric_validity = self._get_metric_validity()
        rest_diagnostics = self._build_rest_diagnostics()
        main_kpi_rows = self._get_main_kpi_rows()
        current_sharing_proxy_rows = self._get_current_sharing_proxy_rows()
        get_resistance_audit = self._compute_get_resistance_audit()
        get_effective_resistance_audit = self._compute_get_effective_resistance_audit()

        return {
            "experiment": {
                "name": self.experiment_name,
                "generated_at": self.generated_at,
                "cell_model_backend": self.cell_model_backend,
            },
            "configuration": {
                "charge_voltage_target_v": float(self.sim_config.charge_voltage_target_v),
                "discharge_voltage_cutoff_v": float(self.sim_config.discharge_voltage_cutoff_v),
                "cv_safety_timeout_s": float(self.sim_config.cv_safety_timeout_s),
                "rest_after_charge_s": float(self.sim_config.rest_after_charge_s),
                "rest_after_discharge_s": float(self.sim_config.rest_after_discharge_s),
                "cv_taper_current_threshold_a_fraction": float(
                    self.sim_config.cv_taper_current_threshold_a_fraction
                ),
                "pack_current_a": self.pack_current,
                "cell_a_capacity_ah": self.capacity_a_ah,
                "cell_b_capacity_ah": self.capacity_b_ah,
            },
            "runtime": {
                "wall_time_s": round(self.runtime_wall_s, 2),
                "cycles_requested": self.sim_result.full_cycle_count_requested,
                "cycles_completed": self.sim_result.full_cycles_completed,
                "events_requested": self.sim_result.event_count_requested,
                "events_executed": self.sim_result.event_count_executed,
                "rest_interval_count": rest_diagnostics.get("count", 0),
                "total_rest_time_s": round(float(rest_diagnostics.get("total_rest_time_s", 0.0)), 3),
            },
            "rest_diagnostics": rest_diagnostics,
            "capacity_retention": cap_ret,
            "resistance_growth": res_growth,
            "main_kpi": main_kpi_rows,
            "current_sharing_diagnostics": {
                "label": CURRENT_SHARING_PROXY_LABEL,
                "effective_label": EFFECTIVE_RESISTANCE_LABEL,
                "disclaimer": CURRENT_SHARING_PROXY_DISCLAIMER,
                "proxy_rows": current_sharing_proxy_rows,
                "proxy_trend_audit": get_resistance_audit,
                "effective_trend_audit": get_effective_resistance_audit,
            },
            "get_resistance_audit": get_resistance_audit,
            "get_effective_resistance_audit": get_effective_resistance_audit,
            "degradation_diagnostics": degradation_diagnostics,
            "pybamm_variable_availability_report": pybamm_variable_availability,
            "metric_validity": metric_validity,
            "termination_analysis": term,
            "status": status_info,
            "artifacts": dict(self.sim_result.aging_artifacts),
        }

    def to_markdown(self) -> str:
        """Generate human-readable markdown report."""
        data = self.to_dict()
        exp = data["experiment"]
        cfg = data["configuration"]
        runtime = data["runtime"]
        cap = data["capacity_retention"]
        res = data["resistance_growth"]
        kpi_rows = data.get("main_kpi", [])
        current_sharing_diag = data.get("current_sharing_diagnostics", {})
        current_sharing_rows = current_sharing_diag.get("proxy_rows", [])
        get_r_audit = current_sharing_diag.get("proxy_trend_audit", {})
        get_reff_audit = current_sharing_diag.get("effective_trend_audit", {})
        diag = data["degradation_diagnostics"]
        pybamm_availability = data.get("pybamm_variable_availability_report", {})
        rest_diag = data.get("rest_diagnostics", {})
        validity = data["metric_validity"]
        term = data["termination_analysis"]
        status = data["status"]

        lines = []

        # Header
        if exp["name"]:
            lines.append(f"# Experiment Report: {exp['name']}\n")
        else:
            lines.append("# Experiment Report\n")

        lines.append(f"**Generated**: {exp['generated_at']}")
        lines.append(f"**Backend**: {exp['cell_model_backend']}\n")

        # Status Badge
        status_str = status["overall_status"]
        if status_str == "PASS":
            badge = "✅ PASS"
        elif status_str == "WARNING":
            badge = "⚠️ WARNING"
        else:
            badge = "❌ FAIL"
        lines.append(f"## Status: {badge}\n")

        if status["failures"]:
            lines.append("### Failures")
            for failure in status["failures"]:
                lines.append(f"- {failure}")
            lines.append("")

        if status["warnings"]:
            lines.append("### Warnings")
            for warning in status["warnings"]:
                lines.append(f"- {warning}")
            lines.append("")

        # Configuration
        lines.append("## Configuration\n")
        lines.append("| Parameter | Value |")
        lines.append("|-----------|-------|")
        lines.append(f"| Charge Voltage Target | {_fmt_float(cfg['charge_voltage_target_v'], '.3f')} V |")
        lines.append(f"| Discharge Cutoff | {_fmt_float(cfg['discharge_voltage_cutoff_v'], '.3f')} V |")
        lines.append(f"| CV Safety Timeout | {_fmt_float(cfg['cv_safety_timeout_s'], '.0f')} s |")
        lines.append(f"| Rest After Charge | {_fmt_float(cfg.get('rest_after_charge_s'), '.0f')} s |")
        lines.append(f"| Rest After Discharge | {_fmt_float(cfg.get('rest_after_discharge_s'), '.0f')} s |")
        taper_pct = _fmt_pct(
            cfg['cv_taper_current_threshold_a_fraction'] * 100
            if cfg['cv_taper_current_threshold_a_fraction'] is not None
            else None,
            ".1f"
        )
        lines.append(f"| CV Taper Current | {taper_pct} C |")
        lines.append(f"| Pack Current | {_fmt_float(cfg['pack_current_a'], '.2f')} A |")
        lines.append(f"| Cell A Capacity | {_fmt_float(cfg['cell_a_capacity_ah'], '.2f')} Ah |")
        lines.append(f"| Cell B Capacity | {_fmt_float(cfg['cell_b_capacity_ah'], '.2f')} Ah |")
        lines.append("")

        # Runtime Statistics
        lines.append("## Runtime Statistics\n")
        lines.append(f"**Wall Time**: {_fmt_float(runtime['wall_time_s'], '.1f')} s")
        lines.append(f"**Full Cycles**: {runtime['cycles_completed']}/{runtime['cycles_requested']} completed")
        lines.append(f"**Events** (Charge/Discharge): {runtime['events_executed']}/{runtime['events_requested']} executed\n")
        lines.append(f"**Rest Intervals**: {runtime.get('rest_interval_count', 0)}")
        lines.append(f"**Total Rest Time**: {_fmt_float(runtime.get('total_rest_time_s'), '.1f')} s\n")

        # Rest Diagnostics
        lines.append("## Rest Diagnostics\n")
        lines.append(f"**Intervals Captured**: {rest_diag.get('count', 0)}")
        lines.append(f"**Total Rest Time**: {_fmt_float(rest_diag.get('total_rest_time_s'), '.1f')} s")
        lines.append(
            f"**Max |VA-VB| Before Rest**: {_fmt_float(rest_diag.get('max_abs_voltage_delta_before_rest_v'), '.6f')} V"
        )
        lines.append(
            f"**Max |VA-VB| After Rest**: {_fmt_float(rest_diag.get('max_abs_voltage_delta_after_rest_v'), '.6f')} V"
        )
        lines.append(
            f"**Max |VA-VB| During Rest**: {_fmt_float(rest_diag.get('max_abs_voltage_delta_during_rest_v'), '.6f')} V"
        )
        lines.append("")
        lines.append(
            "| Event | Direction | Rest Begin (s) | Rest End (s) | Duration (s) | "
            "VA Before (V) | VB Before (V) | VA After (V) | VB After (V) | "
            "dV Before (V) | dV After (V) | Ipack After (A) | Max abs Ipack Rest (A) | "
            "SOC Div Before (%) | SOC Div After (%) |"
        )
        lines.append(
            "|-------|-----------|----------------|--------------|--------------|"
            "---------------|---------------|--------------|--------------|"
            "--------------|-------------|----------------|--------------------|"
            "-------------------|------------------|"
        )
        intervals = rest_diag.get("intervals", [])
        if intervals:
            for row in intervals:
                lines.append(
                    f"| {row.get('event_cycle_index')} | {row.get('event_direction')} | "
                    f"{_fmt_float(row.get('rest_begin_time_s'), '.1f')} | "
                    f"{_fmt_float(row.get('rest_end_time_s'), '.1f')} | "
                    f"{_fmt_float(row.get('rest_duration_s_actual'), '.1f')} | "
                    f"{_fmt_float(row.get('cell_a_voltage_before_rest_v'), '.6f')} | "
                    f"{_fmt_float(row.get('cell_b_voltage_before_rest_v'), '.6f')} | "
                    f"{_fmt_float(row.get('cell_a_voltage_after_rest_v'), '.6f')} | "
                    f"{_fmt_float(row.get('cell_b_voltage_after_rest_v'), '.6f')} | "
                    f"{_fmt_float(row.get('cell_voltage_delta_before_rest_v'), '.6f')} | "
                    f"{_fmt_float(row.get('cell_voltage_delta_after_rest_v'), '.6f')} | "
                    f"{_fmt_float(row.get('pack_current_after_rest_a'), '.6f')} | "
                    f"{_fmt_float(row.get('max_abs_pack_current_during_rest_a'), '.6f')} | "
                    f"{_fmt_float(row.get('soc_divergence_before_rest_pct'), '.6f')} | "
                    f"{_fmt_float(row.get('soc_divergence_after_rest_pct'), '.6f')} |"
                )
        else:
            lines.append("| N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A |")
        lines.append("")

        # Main KPI (required reduced set)
        lines.append("## Main KPI\n")
        lines.append("| Cycle | Capacity (Ah) | SOH (%) |")
        lines.append("|-------|---------------|---------|")
        if kpi_rows:
            for row in kpi_rows:
                lines.append(
                    f"| {row.get('cycle')} | {_fmt_float(row.get('capacity_ah'), '.4f')} | {_fmt_float(row.get('soh_pct'), '.2f')} |"
                )
        else:
            lines.append("| N/A | N/A | N/A |")
        lines.append("")

        # Current-sharing proxy diagnostics
        lines.append("## Current-Sharing Diagnostics\n")
        lines.append(f"**Metric**: {current_sharing_diag.get('label', CURRENT_SHARING_PROXY_LABEL)}")
        lines.append(f"**Disclaimer**: {current_sharing_diag.get('disclaimer', CURRENT_SHARING_PROXY_DISCLAIMER)}")
        lines.append("")
        lines.append(f"| Cycle | {CURRENT_SHARING_PROXY_LABEL} | {EFFECTIVE_RESISTANCE_LABEL} |")
        lines.append("|-------|--------------------------------------------|------------------------------|")
        if current_sharing_rows:
            for row in current_sharing_rows:
                lines.append(
                    f"| {row.get('cycle')} | {_fmt_float(row.get('soc_based_current_sharing_resistance_proxy_ohm'), '.6f')} | {_fmt_float(row.get('effective_resistance_ohm'), '.6f')} |"
                )
        else:
            lines.append("| N/A | N/A | N/A |")
        lines.append("")

        lines.append("### SOC-Based Current-Sharing Proxy Trend Audit\n")
        if get_r_audit.get("available"):
            lines.append(f"- Baseline used: {get_r_audit.get('baseline_used')}")
            lines.append(
                f"- Raw first cycle_summary value: {_fmt_float(get_r_audit.get('raw_first_cycle_summary_ohm'), '.6f')} Ohm"
            )
            lines.append(
                f"- First valid full-cycle KPI value: {_fmt_float(get_r_audit.get('first_valid_full_cycle_kpi_ohm'), '.6f')} Ohm"
            )
            lines.append(
                f"- Final full-cycle KPI value: {_fmt_float(get_r_audit.get('final_full_cycle_kpi_ohm'), '.6f')} Ohm"
            )
            lines.append(f"- Initial: {_fmt_float(get_r_audit.get('initial_ohm'), '.6f')} Ohm")
            lines.append(f"- Final: {_fmt_float(get_r_audit.get('final_ohm'), '.6f')} Ohm")
            lines.append(f"- Delta: {_fmt_float(get_r_audit.get('delta_ohm'), '.6f')} Ohm")
            lines.append(f"- Delta vs Initial: {_fmt_pct(get_r_audit.get('delta_pct'), '.2f')}")
            lines.append(f"- Nondecreasing across cycles: {get_r_audit.get('nondecreasing')}")
            lines.append(f"- Increasing (final > initial): {get_r_audit.get('increasing')}")
            if get_r_audit.get("baseline_mismatch_detected"):
                lines.append(f"- Warning: {get_r_audit.get('baseline_mismatch_warning')}")
        else:
            lines.append(f"- {get_r_audit.get('note', 'No audit data available.')}")
        lines.append("")

        lines.append("### get_effective_resistance() Trend Audit\n")
        if get_reff_audit.get("available"):
            lines.append(f"- Baseline used: {get_reff_audit.get('baseline_used')}")
            lines.append(
                f"- Raw first cycle_summary value: {_fmt_float(get_reff_audit.get('raw_first_cycle_summary_ohm'), '.6f')} Ohm"
            )
            lines.append(
                f"- First valid full-cycle KPI value: {_fmt_float(get_reff_audit.get('first_valid_full_cycle_kpi_ohm'), '.6f')} Ohm"
            )
            lines.append(
                f"- Final full-cycle KPI value: {_fmt_float(get_reff_audit.get('final_full_cycle_kpi_ohm'), '.6f')} Ohm"
            )
            lines.append(f"- Initial: {_fmt_float(get_reff_audit.get('initial_ohm'), '.6f')} Ohm")
            lines.append(f"- Final: {_fmt_float(get_reff_audit.get('final_ohm'), '.6f')} Ohm")
            lines.append(f"- Delta: {_fmt_float(get_reff_audit.get('delta_ohm'), '.6f')} Ohm")
            lines.append(f"- Delta vs Initial: {_fmt_pct(get_reff_audit.get('delta_pct'), '.2f')}")
            lines.append(f"- Nondecreasing across cycles: {get_reff_audit.get('nondecreasing')}")
            lines.append(f"- Increasing (final > initial): {get_reff_audit.get('increasing')}")
            if get_reff_audit.get("baseline_mismatch_detected"):
                lines.append(f"- Warning: {get_reff_audit.get('baseline_mismatch_warning')}")
        else:
            lines.append(f"- {get_reff_audit.get('note', 'No audit data available.')}")
        lines.append("")

        # Metric Validity
        lines.append("## Metric Validity\n")
        lines.append(f"- FCC source: {validity.get('fcc_estimate_source')}")
        lines.append(f"- SOH source: {validity.get('soh_estimate_source')}")
        lines.append(f"- Nominal capacity: {validity.get('nominal_capacity_definition')}")
        lines.append(f"- Throughput capacity: {validity.get('throughput_capacity_definition')}")
        lines.append(f"- Degradation diagnostics: {validity.get('degradation_diagnostics_definition')}")
        lines.append(f"- Resistance proxy: {validity.get('resistance_proxy_definition')}")
        lines.append(f"- Diagnostic resistance note: {validity.get('diagnostic_resistance_note')}")
        lines.append(f"- Physical FCC candidate: {validity.get('physical_fcc_candidate_definition')}")
        lines.append(f"- Physical SOH: {validity.get('physical_soh_definition')}")
        lines.append(f"- Reporting rule: {validity.get('reporting_rule')}")
        if validity.get('physical_soh_note'):
            lines.append(f"- Note: {validity.get('physical_soh_note')}")
        lines.append("")

        # Cycle Summary (grouped by Full Cycle)
        lines.append("## Cycle Summary\n")
        if self.sim_result.cycle_summaries:
            cycles = self.sim_result.cycle_summaries
            
            # Group events into full cycles (Discharge + Charge pairs)
            full_cycle_num = 1
            i = 0
            while i < len(cycles):
                curr = cycles[i]
                curr_direction = curr.get("direction", "")
                
                # Get next cycle if available (should be opposite direction)
                next_cycle = cycles[i + 1] if i + 1 < len(cycles) else None
                next_direction = next_cycle.get("direction", "") if next_cycle else ""
                
                # Determine if this is a full cycle pair (Discharge + Charge)
                if curr_direction in ["Discharge", "Charge"] and next_direction in ["Discharge", "Charge"] and curr_direction != next_direction:
                    # This is a full cycle pair
                    discharge = curr if curr_direction == "Discharge" else next_cycle
                    charge = next_cycle if curr_direction == "Discharge" else curr
                    
                    lines.append(f"### Full Cycle {full_cycle_num}\n")
                    lines.append("| Event | Direction | End SOC | End V | Reason |")
                    lines.append("|-------|-----------|---------|-------|--------|")
                    
                    for event_num, event_cycle in enumerate([discharge, charge], 1):
                        if event_cycle:
                            end_soc_a = event_cycle.get("end_soc_a_pct", 0)
                            end_soc_b = event_cycle.get("end_soc_b_pct", 0)
                            avg_end_soc = (end_soc_a + end_soc_b) / 2.0
                            end_va = event_cycle.get("end_va_v", 0)
                            end_vb = event_cycle.get("end_vb_v", 0)
                            avg_end_v = (end_va + end_vb) / 2.0
                            direction = event_cycle.get("direction", "?")
                            reason = event_cycle.get("termination_reason", "Unknown")
                            reason_clean = _parse_termination_reason(reason)
                            
                            lines.append(
                                f"| {event_num} | {direction} | {avg_end_soc:.2f}% | {avg_end_v:.3f}V | {reason_clean} |"
                            )
                    
                    # Add capacity info at end of full cycle (after charge event)
                    if charge:
                        fcc_pack = charge.get("fcc_estimate_pack_ah")
                        fcc_a = charge.get("fcc_estimate_a_ah")
                        fcc_b = charge.get("fcc_estimate_b_ah")
                        soh = charge.get("soh_pack_pct")
                        
                        lines.append("")
                        if fcc_pack is not None:
                            lines.append(f"**Capacity at end of Full Cycle {full_cycle_num}:**")
                            lines.append(f"- Pack: {_fmt_float(fcc_pack, '.3f')} Ah | Cell A: {_fmt_float(fcc_a, '.3f')} Ah | Cell B: {_fmt_float(fcc_b, '.3f')} Ah")
                            if soh is not None:
                                lines.append(f"- SOH: {_fmt_pct(soh, '.1f')}")
                            source_note = charge.get("fcc_estimate_source") or "unknown"
                            lines.append(f"- Source: {source_note}")
                            lines.append("")
                    
                    full_cycle_num += 1
                    i += 2
                else:
                    # Single event without pair (shouldn't happen in normal operation)
                    end_soc_a = curr.get("end_soc_a_pct", 0)
                    end_soc_b = curr.get("end_soc_b_pct", 0)
                    avg_end_soc = (end_soc_a + end_soc_b) / 2.0
                    end_va = curr.get("end_va_v", 0)
                    end_vb = curr.get("end_vb_v", 0)
                    avg_end_v = (end_va + end_vb) / 2.0
                    direction = curr.get("direction", "?")
                    reason = curr.get("termination_reason", "Unknown")
                    reason_clean = _parse_termination_reason(reason)
                    
                    lines.append(f"### Event {curr.get('cycle_index', '?')}\n")
                    lines.append(f"**{direction}**: {avg_end_soc:.2f}% SOC, {avg_end_v:.3f}V, **{reason_clean}**\n")
                    
                    i += 1
        else:
            lines.append("*No cycle data available*\n")

        # Capacity Retention
        lines.append("## Capacity Retention\n")
        source_note = cap.get("fcc_estimate_source") or "unknown"
        soh_source_note = cap.get("soh_estimate_source") or "unknown"
        interpretation_note = cap.get("interpretation_note")
        lines.append(f"**Metric Source**: FCC={source_note}, SOH={soh_source_note}")
        if interpretation_note:
            lines.append(f"**Interpretation**: {interpretation_note}")
        lines.append("")
        if cap["capacity_retention_pct"] is not None:
            lines.append(
                f"**Pack FCC Retention**: {_fmt_pct(cap['capacity_retention_pct'], '.1f')}"
            )
            pack_initial = _fmt_float(cap['pack_fcc_initial_ah'], '.3f')
            pack_final = _fmt_float(cap['pack_fcc_final_ah'], '.3f')
            lines.append(f"- Initial: {pack_initial} Ah")
            lines.append(f"- Final: {pack_final} Ah")
            if cap["cell_a_retention_pct"] is not None:
                lines.append(f"- Cell A: {_fmt_pct(cap['cell_a_retention_pct'], '.1f')}")
            if cap["cell_b_retention_pct"] is not None:
                lines.append(f"- Cell B: {_fmt_pct(cap['cell_b_retention_pct'], '.1f')}")
        else:
            lines.append("*No capacity data available*")
        lines.append("")

        # Degradation Diagnostics
        lines.append("## Degradation Diagnostics\n")
        lines.append("### Diagnostic Resistance (PyBaMM Variable)\n")
        if res["cell_a_r_initial_mohm"] is not None:
            lines.append("**Cell A**:")
            lines.append(f"- Initial: {_fmt_float(res['cell_a_r_initial_mohm'], '.2f')} mΩ")
            lines.append(f"- Final: {_fmt_float(res['cell_a_r_final_mohm'], '.2f')} mΩ")
            if res["cell_a_r_growth_pct"] is not None:
                lines.append(f"- Growth: {res['cell_a_r_growth_pct']:+.1f}%")
        if res["cell_b_r_initial_mohm"] is not None:
            lines.append("**Cell B**:")
            lines.append(f"- Initial: {_fmt_float(res['cell_b_r_initial_mohm'], '.2f')} mΩ")
            lines.append(f"- Final: {_fmt_float(res['cell_b_r_final_mohm'], '.2f')} mΩ")
            if res["cell_b_r_growth_pct"] is not None:
                lines.append(f"- Growth: {res['cell_b_r_growth_pct']:+.1f}%")
        if res["cell_a_r_initial_mohm"] is None and res["cell_b_r_initial_mohm"] is None:
            lines.append("*No diagnostic resistance data available*")
        lines.append("")

        selected_variables = diag.get("selected_variables", [])
        lines.append(f"**Selected Variables**: {len(selected_variables)}")
        for cell_name, cell_diag in diag.get("cells", {}).items():
            title = cell_name.replace("_", " ").title()
            lines.append("")
            lines.append(f"### {title}\n")
            lines.append(
                f"Available: {cell_diag.get('available_count', 0)} | Unavailable: {cell_diag.get('unavailable_count', 0)}"
            )
            lines.append("")
            lines.append("| Variable | Initial | Final | Delta | Status |")
            lines.append("|----------|---------|-------|-------|--------|")
            for variable_name in selected_variables:
                payload = cell_diag.get("variables", {}).get(variable_name, {})
                if payload.get("available"):
                    status_text = "available"
                    initial_text = _fmt_float(payload.get("initial"), ".6g")
                    final_text = _fmt_float(payload.get("final"), ".6g")
                    delta_text = _fmt_float(payload.get("delta"), ".6g")
                else:
                    status_text = payload.get("unavailable_reason") or "unavailable"
                    initial_text = "N/A"
                    final_text = "N/A"
                    delta_text = "N/A"
                lines.append(
                    f"| {variable_name} | {initial_text} | {final_text} | {delta_text} | {status_text} |"
                )
            unavailable = cell_diag.get("unavailable_variables", {})
            if unavailable:
                lines.append("")
                lines.append("Unavailable reasons:")
                for variable_name, reason in unavailable.items():
                    lines.append(f"- {variable_name}: {reason}")
                lines.append("")

        # PyBaMM keyword variable availability diagnostics
        search_terms = pybamm_availability.get("search_terms", [])
        lines.append("### PyBaMM Keyword Variable Availability\n")
        lines.append(f"Search terms: {', '.join(search_terms) if search_terms else 'N/A'}")
        lines.append("")
        for cell_name, cell_diag in pybamm_availability.get("cells", {}).items():
            title = cell_name.replace("_", " ").title()
            lines.append(f"#### {title}\n")
            lines.append(
                f"Matched variables: {cell_diag.get('matched_variable_count', 0)} | "
                f"Available: {cell_diag.get('available_count', 0)} | "
                f"Unavailable: {cell_diag.get('unavailable_count', 0)}"
            )
            if cell_diag.get("unavailable_reason"):
                lines.append(f"Note: {cell_diag.get('unavailable_reason')}")
            lines.append("")
            lines.append("| Variable | Units | First | Last | Delta | Available |")
            lines.append("|----------|-------|-------|------|-------|-----------|")
            matched = cell_diag.get("matched_variables", {})
            if matched:
                for variable_name, payload in matched.items():
                    lines.append(
                        f"| {variable_name} | {payload.get('units') or 'N/A'} | "
                        f"{_fmt_float(payload.get('initial'), '.6g')} | "
                        f"{_fmt_float(payload.get('final'), '.6g')} | "
                        f"{_fmt_float(payload.get('delta'), '.6g')} | "
                        f"{bool(payload.get('available'))} |"
                    )
            else:
                lines.append("| N/A | N/A | N/A | N/A | N/A | False |")
            lines.append("")

        # Termination Analysis
        lines.append("## Termination Analysis\n")
        lines.append(f"**Primary Reason**: {term['primary_reason']}")
        lines.append(
            f"**Completion**: {'✅ Normal' if term['cycles_complete'] else '⚠️ Incomplete'}"
        )
        lines.append("")
        lines.append("**Termination Counts** (by cause):")
        lines.append(f"- CV Timeout: {term['termination_cv_timeout_count']}")
        lines.append(f"- CV Taper: {term['termination_cv_taper_count']}")
        lines.append(f"- Voltage Limit: {term['termination_voltage_count']}")
        lines.append(f"- Max Cycle Time: {term['termination_max_cycle_time_count']}")
        lines.append("")

        # Artifacts
        if data.get("artifacts"):
            lines.append("## Generated Artifacts\n")
            for name, path in sorted(data["artifacts"].items()):
                display_name = name.replace("_", " ").title()
                lines.append(f"- **{display_name}**: `{path}`")
            lines.append("")

        return "\n".join(lines)

    def save(self, output_dir: str | Path) -> dict[str, str]:
        """Save report to markdown and JSON files.

        Returns:
            Dictionary with keys 'markdown' and 'json' pointing to saved files.
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Optional: generate current-sharing proxy/effective resistance trend plots.
        try:
            import matplotlib.pyplot as plt

            proxy_rows = self._get_current_sharing_proxy_rows()
            xs = [
                int(r["cycle"])
                for r in proxy_rows
                if isinstance(r.get("cycle"), int)
                and isinstance(r.get("soc_based_current_sharing_resistance_proxy_ohm"), (int, float))
            ]
            ys = [
                float(r["soc_based_current_sharing_resistance_proxy_ohm"])
                for r in proxy_rows
                if isinstance(r.get("cycle"), int)
                and isinstance(r.get("soc_based_current_sharing_resistance_proxy_ohm"), (int, float))
            ]
            ys_reff = [
                float(r["effective_resistance_ohm"])
                for r in proxy_rows
                if isinstance(r.get("cycle"), int)
                and isinstance(r.get("effective_resistance_ohm"), (int, float))
            ]
            if xs and ys:
                fig, ax = plt.subplots(figsize=(8, 4))
                ax.plot(xs, ys, marker="o")
                ax.set_title("SOC-based current-sharing resistance proxy vs Full Cycle")
                ax.set_xlabel("Full Cycle")
                ax.set_ylabel(CURRENT_SHARING_PROXY_LABEL)
                ax.grid(True, alpha=0.3)
                fig.tight_layout()
                png_path = output_dir / "soc_based_current_sharing_resistance_proxy_vs_cycle.png"
                fig.savefig(png_path, dpi=150)
                plt.close(fig)
                self.sim_result.aging_artifacts[
                    "soc_based_current_sharing_resistance_proxy_vs_cycle_png"
                ] = str(png_path)

            if xs and ys_reff and len(xs) == len(ys_reff):
                fig, ax = plt.subplots(figsize=(8, 4))
                ax.plot(xs, ys_reff, marker="o", color="tab:orange")
                ax.set_title("get_effective_resistance() vs Full Cycle")
                ax.set_xlabel("Full Cycle")
                ax.set_ylabel(EFFECTIVE_RESISTANCE_LABEL)
                ax.grid(True, alpha=0.3)
                fig.tight_layout()
                png_reff = output_dir / "get_effective_resistance_vs_cycle.png"
                fig.savefig(png_reff, dpi=150)
                plt.close(fig)
                self.sim_result.aging_artifacts[
                    "get_effective_resistance_vs_cycle_png"
                ] = str(png_reff)
        except Exception:
            # Plot generation is best-effort and must not block report output.
            pass

        # Save JSON
        json_path = output_dir / "experiment_report.json"
        with open(json_path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

        # Save Markdown
        md_path = output_dir / "experiment_report.md"
        with open(md_path, "w") as f:
            f.write(self.to_markdown())

        return {
            "markdown": str(md_path),
            "json": str(json_path),
        }
