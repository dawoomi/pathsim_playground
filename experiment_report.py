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
        if self.sim_result.cycle_summaries:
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

    def to_dict(self) -> dict[str, Any]:
        """Convert report to structured dictionary."""
        cap_ret = self._compute_capacity_retention()
        res_growth = self._compute_resistance_growth()
        term = self._analyze_termination()
        status_info = self._determine_status()

        return {
            "experiment": {
                "name": self.experiment_name,
                "generated_at": self.generated_at,
                "cell_model_backend": self.cell_model_backend,
            },
            "configuration": {
                "charge_voltage_target_v": float(self.sim_config.charge_voltage_target_v),
                "charge_voltage_limit_v": float(self.sim_config.charge_voltage_limit_v),
                "discharge_voltage_cutoff_v": float(self.sim_config.discharge_voltage_cutoff_v),
                "cv_safety_timeout_s": float(self.sim_config.cv_safety_timeout_s),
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
            },
            "capacity_retention": cap_ret,
            "resistance_growth": res_growth,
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

        # Resistance Growth
        lines.append("## Resistance Growth\n")
        if res["cell_a_r_initial_mohm"] is not None:
            lines.append("**Cell A**:")
            lines.append(
                f"- Initial: {_fmt_float(res['cell_a_r_initial_mohm'], '.2f')} mΩ"
            )
            lines.append(
                f"- Final: {_fmt_float(res['cell_a_r_final_mohm'], '.2f')} mΩ"
            )
            if res["cell_a_r_growth_pct"] is not None:
                growth_val = res["cell_a_r_growth_pct"]
                lines.append(f"- Growth: {growth_val:+.1f}%")
            lines.append("")

        if res["cell_b_r_initial_mohm"] is not None:
            lines.append("**Cell B**:")
            lines.append(
                f"- Initial: {_fmt_float(res['cell_b_r_initial_mohm'], '.2f')} mΩ"
            )
            lines.append(
                f"- Final: {_fmt_float(res['cell_b_r_final_mohm'], '.2f')} mΩ"
            )
            if res["cell_b_r_growth_pct"] is not None:
                growth_val = res["cell_b_r_growth_pct"]
                lines.append(f"- Growth: {growth_val:+.1f}%")
            lines.append("")

        if res["cell_a_r_initial_mohm"] is None:
            lines.append("*No resistance data available*\n")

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
