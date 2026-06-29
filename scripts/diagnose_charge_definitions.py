#!/usr/bin/env python3
"""Standalone diagnostic for charge definitions and thresholds.

Does NOT modify production simulation behavior.
Saves output to scripts/output/<timestamped-folder>/report.txt and report.json
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

import pybamm
import simulation_engine as se
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from pathsim import Connection
from pybamm_cell_model import PyBaMMCellModel


@dataclass
class ThresholdInfo:
    name: str
    value_v: float
    used_for: str
    level: str
    code_reference: str


def _integrate_abs_current_ah(currents_a: list[float], dt_s: float) -> float:
    return sum(abs(i) * dt_s / 3600.0 for i in currents_a)


def main() -> None:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts") / "output" / f"charge_definition_diag_{ts}"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1) Threshold inventory from production code + model params
    params = pybamm.ParameterValues("Chen2020")
    model_upper_cutoff = float(params["Upper voltage cut-off [V]"])
    model_lower_cutoff = float(params["Lower voltage cut-off [V]"])

    thresholds = [
        ThresholdInfo(
            name="CHARGE_VOLTAGE_TARGET",
            value_v=float(se.CHARGE_VOLTAGE_TARGET),
            used_for="CV current controller target and taper-termination prerequisite (v_avg >= target)",
            level="average-cell-level",
            code_reference="simulation_engine: CHARGE_VOLTAGE_TARGET",
        ),
        ThresholdInfo(
            name="CV_ENTRY_V_PER_CELL",
            value_v=float(se.CV_ENTRY_V_PER_CELL),
            used_for="CC->CV transition trigger (condition on v_max)",
            level="max-cell-level",
            code_reference="simulation_engine: charge loop CV entry condition",
        ),
        ThresholdInfo(
            name="SAFETY_MAX_CELL_V",
            value_v=float(se.SAFETY_MAX_CELL_V),
            used_for="cell-voltage safety protection",
            level="max-cell-level and cell-level",
            code_reference="simulation_engine: SAFETY_MAX_CELL_V + _calculate_per_cell_cv_currents",
        ),
        ThresholdInfo(
            name="DISCHARGE_VOLTAGE_CUTOFF",
            value_v=float(se._DISCHARGE_VOLTAGE_CUTOFF_V),
            used_for="discharge cycle termination",
            level="cell-level (any cell)",
            code_reference="simulation_engine: _cycle_end_reason (discharge branch)",
        ),
        ThresholdInfo(
            name="MODEL_UPPER_VOLTAGE_CUTOFF",
            value_v=model_upper_cutoff,
            used_for="DFN event bound inside PyBaMM model",
            level="cell-model internal",
            code_reference="PyBaMM Chen2020 parameter set",
        ),
        ThresholdInfo(
            name="MODEL_LOWER_VOLTAGE_CUTOFF",
            value_v=model_lower_cutoff,
            used_for="DFN event bound inside PyBaMM model",
            level="cell-model internal",
            code_reference="PyBaMM Chen2020 parameter set",
        ),
    ]

    # 2) Run one discharge->charge sequence; analyze first charge cycle (#2)
    cell_a = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")
    cell_b = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")

    pack_current = 10.0  # 1C for 10Ah pack
    dt = 1.0

    current_source = CurrentSource(current=pack_current)
    pack = ParallelPackBlock(
        cell_a=cell_a,
        cell_b=cell_b,
        current_sharing_source="Placeholder Resistance",
    )
    connections = [Connection(current_source[0], pack[0])]
    blocks = [current_source, pack]

    result = se.run_simulation(
        blocks=blocks,
        connections=connections,
        current_source=current_source,
        parallel_pack=pack,
        dt=dt,
        simulation_mode="Full Cycle Mode",
        sim_duration=None,
        max_cycle_time=20000.0,
        pack_current=pack_current,
        cycle_count=2,
        alternate_charge_discharge=True,
        soc_lower_bound=0.0,
        soc_upper_bound=100.0,
    )

    charge_idxs = [i for i, c in enumerate(result.cycle_index_trace) if int(c) == 2]
    if not charge_idxs:
        raise RuntimeError("Charge cycle (#2) not reached")

    i0 = charge_idxs[0]
    i1 = charge_idxs[-1]

    # CC->CV transition timestamp and voltage (exact production condition)
    cv_entry_idx = None
    for i in charge_idxs:
        va = float(result.va_trace[i])
        vb = float(result.vb_trace[i])
        v_max = max(va, vb)
        if v_max >= se.CV_ENTRY_V_PER_CELL:
            cv_entry_idx = i
            break

    if cv_entry_idx is None:
        cc_duration_s = float(result.time_trace[i1] - result.time_trace[i0])
        cv_duration_s = 0.0
        cv_entry_time_s = None
        cv_entry_va = None
        cv_entry_vb = None
        cv_entry_vavg = None
        cv_entry_vmax = None
    else:
        cc_duration_s = float(result.time_trace[cv_entry_idx] - result.time_trace[i0])
        cv_duration_s = float(result.time_trace[i1] - result.time_trace[cv_entry_idx])
        cv_entry_time_s = float(result.time_trace[cv_entry_idx])
        cv_entry_va = float(result.va_trace[cv_entry_idx])
        cv_entry_vb = float(result.vb_trace[cv_entry_idx])
        cv_entry_vavg = 0.5 * (cv_entry_va + cv_entry_vb)
        cv_entry_vmax = max(cv_entry_va, cv_entry_vb)

    # SOC definitions in production
    soc_basis = {
        "cell_level_formula": "SOC_cell = initial_soc_pct - discharge_ah / capacity_ah_cell * 100 (clamped 0..100)",
        "capacity_basis": "individual cell capacity (for this run: 5Ah per cell)",
        "pack_soc_defined_in_production": False,
        "pack_soc_note": "No explicit pack SOC state in simulation_engine; app displays per-cell SOC traces.",
        "average_soc_diagnostic_only": True,
    }

    # Throughput basis in production/diagnostic
    # Production simulation_engine stores currents/traces; it does not define a single 'charge throughput' metric.
    pack_currents = [float(result.ia_trace[i] + result.ib_trace[i]) for i in charge_idxs]
    cell_a_currents = [float(result.ia_trace[i]) for i in charge_idxs]
    cell_b_currents = [float(result.ib_trace[i]) for i in charge_idxs]

    pack_ah_throughput = _integrate_abs_current_ah(pack_currents, dt)
    cell_a_ah_throughput = _integrate_abs_current_ah(cell_a_currents, dt)
    cell_b_ah_throughput = _integrate_abs_current_ah(cell_b_currents, dt)

    ia_term = float(result.ia_trace[i1])
    ib_term = float(result.ib_trace[i1])
    ipack_term = ia_term + ib_term
    max_cell_voltage_v = max(
        max(float(result.va_trace[i]), float(result.vb_trace[i]))
        for i in charge_idxs
    )
    termination_reason = result.cycle_reasons[1] if len(result.cycle_reasons) > 1 else "N/A"
    cv_ended_by_taper_current = "cv_taper_current" in termination_reason
    cv_ended_by_safety_timeout = "cv_safety_timeout" in termination_reason

    report = {
        "run_config": {
            "chemistry": "Chen2020 DFN",
            "cell_a_capacity_ah": 5.0,
            "cell_b_capacity_ah": 5.0,
            "initial_soc_a_pct": 100.0,
            "initial_soc_b_pct": 100.0,
            "pack_current_a": pack_current,
            "dt_s": dt,
            "mode": "Full Cycle Continuous (2 cycles analyzed for first charge cycle)",
        },
        "thresholds": [asdict(t) for t in thresholds],
        "control_logic_summary": {
            "cc_to_cv_transition_controller": "v_max >= CV_ENTRY_V_PER_CELL",
            "charge_termination_controller": "CV termination when (v_avg >= CHARGE_VOLTAGE_TARGET) AND (i_avg_abs <= taper_current_threshold); cv_safety_timeout is fallback only",
            "transition_level_types": {
                "v_max": "max-cell-level",
                "i_avg": "average-of-pack-current-halved in code",
            },
        },
        "soc_definition": soc_basis,
        "throughput_definition": {
            "production_metric_defined": False,
            "production_note": "simulation_engine records current traces only; throughput is post-processed externally.",
            "diagnostic_computation": {
                "pack_ah": "integral(|i_a + i_b| dt)",
                "cell_a_ah": "integral(|i_a| dt)",
                "cell_b_ah": "integral(|i_b| dt)",
            },
        },
        "charge_cycle_2_diagnostics": {
            "initial_soc_a_pct": float(result.soc_a_trace[i0]),
            "initial_soc_b_pct": float(result.soc_b_trace[i0]),
            "final_soc_a_pct": float(result.soc_a_trace[i1]),
            "final_soc_b_pct": float(result.soc_b_trace[i1]),
            "pack_soc_if_defined": None,
            "pack_soc_diagnostic_avg_pct": 0.5 * (float(result.soc_a_trace[i1]) + float(result.soc_b_trace[i1])),
            "initial_voltage_a_v": float(result.va_trace[i0]),
            "initial_voltage_b_v": float(result.vb_trace[i0]),
            "final_voltage_a_v": float(result.va_trace[i1]),
            "final_voltage_b_v": float(result.vb_trace[i1]),
            "pack_ah_throughput": pack_ah_throughput,
            "cell_a_ah_throughput": cell_a_ah_throughput,
            "cell_b_ah_throughput": cell_b_ah_throughput,
            "capacity_basis_used_for_soc": "cell-wise 5Ah each",
            "cc_duration_s": cc_duration_s,
            "cv_duration_s": cv_duration_s,
            "cc_to_cv_transition": {
                "timestamp_s": cv_entry_time_s,
                "va_v": cv_entry_va,
                "vb_v": cv_entry_vb,
                "v_avg_v": cv_entry_vavg,
                "v_max_v": cv_entry_vmax,
            },
            "termination_reason": termination_reason,
            "termination_current": {
                "cell_a_a": ia_term,
                "cell_b_a": ib_term,
                "pack_a": ipack_term,
                "i_avg_abs_a": abs(0.5 * ipack_term),
            },
            "max_cell_voltage_v": max_cell_voltage_v,
            "cv_ended_by_taper_current": cv_ended_by_taper_current,
            "cv_ended_by_safety_timeout": cv_ended_by_safety_timeout,
        },
    }

    # Write outputs
    (out_dir / "report.json").write_text(json.dumps(report, indent=2))

    txt_lines = []
    txt_lines.append("Charge Definitions Diagnostic Report")
    txt_lines.append("=" * 42)
    txt_lines.append("")
    txt_lines.append("Threshold inventory:")
    for t in report["thresholds"]:
        txt_lines.append(f"- {t['name']}: {t['value_v']:.4f}V | level={t['level']} | used_for={t['used_for']}")
    txt_lines.append("")
    txt_lines.append("Control summary:")
    txt_lines.append(f"- CC->CV: {report['control_logic_summary']['cc_to_cv_transition_controller']}")
    txt_lines.append(f"- Charge termination: {report['control_logic_summary']['charge_termination_controller']}")
    txt_lines.append("")
    c2 = report["charge_cycle_2_diagnostics"]
    txt_lines.append("Charge cycle #2 diagnostics (5Ah/5Ah Chen2020):")
    txt_lines.append(f"- Initial SOC A/B: {c2['initial_soc_a_pct']:.6f}% / {c2['initial_soc_b_pct']:.6f}%")
    txt_lines.append(f"- Final SOC A/B: {c2['final_soc_a_pct']:.6f}% / {c2['final_soc_b_pct']:.6f}%")
    txt_lines.append(f"- Pack SOC defined in production: {report['soc_definition']['pack_soc_defined_in_production']}")
    txt_lines.append(f"- Initial V A/B: {c2['initial_voltage_a_v']:.6f}V / {c2['initial_voltage_b_v']:.6f}V")
    txt_lines.append(f"- Final V A/B: {c2['final_voltage_a_v']:.6f}V / {c2['final_voltage_b_v']:.6f}V")
    txt_lines.append(f"- Throughput Ah (pack): {c2['pack_ah_throughput']:.6f}")
    txt_lines.append(f"- Throughput Ah (cell A/B): {c2['cell_a_ah_throughput']:.6f} / {c2['cell_b_ah_throughput']:.6f}")
    txt_lines.append(f"- Capacity basis for SOC: {c2['capacity_basis_used_for_soc']}")
    txt_lines.append(f"- CC duration: {c2['cc_duration_s']:.3f}s")
    txt_lines.append(f"- CV duration: {c2['cv_duration_s']:.3f}s")
    txt_lines.append(
        "- CC->CV transition: "
        f"t={c2['cc_to_cv_transition']['timestamp_s']}, "
        f"v_avg={c2['cc_to_cv_transition']['v_avg_v']}, "
        f"v_max={c2['cc_to_cv_transition']['v_max_v']}"
    )
    txt_lines.append(f"- Termination reason: {c2['termination_reason']}")
    txt_lines.append(
        "- Termination current (A): "
        f"pack={c2['termination_current']['pack_a']:.6f}, "
        f"cellA={c2['termination_current']['cell_a_a']:.6f}, "
        f"cellB={c2['termination_current']['cell_b_a']:.6f}, "
        f"i_avg_abs={c2['termination_current']['i_avg_abs_a']:.6f}"
    )
    txt_lines.append(f"- Max cell voltage during charge: {c2['max_cell_voltage_v']:.6f}V")
    txt_lines.append(f"- CV ended by taper current: {c2['cv_ended_by_taper_current']}")
    txt_lines.append(f"- CV ended by safety timeout: {c2['cv_ended_by_safety_timeout']}")

    (out_dir / "report.txt").write_text("\n".join(txt_lines) + "\n")

    print(f"Diagnostic report saved to: {out_dir}")
    print(f"- {out_dir / 'report.txt'}")
    print(f"- {out_dir / 'report.json'}")


if __name__ == "__main__":
    main()
