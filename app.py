"""Main Streamlit app for S1 parallel-pack current sharing visualization."""

from datetime import datetime
import pickle
import os
from pathlib import Path

import streamlit as st
import matplotlib.pyplot as plt

from pathsim import Connection

from cell_profiles import CELL_PROFILES, get_profile_names
from cell_model import LookupCellModel
from pybamm_cell_model import PyBaMMCellModel
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from simulation_engine import (
    SimulationConfig,
    apply_derived_upper_voltage_cutoff,
    derive_charge_voltage_limit,
    run_simulation,
)
from experiment_report import ExperimentReport


st.set_page_config(page_title="Parallel Pack S1", layout="wide")
st.title("Mixed Cell Pack Design (Parallel) - S1")

st.sidebar.header("Simulation Parameters")
current_mode = st.sidebar.radio("Pack Current Direction", ["Discharge", "Charge"], horizontal=True)
pack_c_rate_magnitude = st.sidebar.slider("Pack Current Magnitude [C-rate]", 0.0, 3.0, 1.0, 0.01)
cell_model_backend = st.sidebar.selectbox(
    "Cell Model Backend",
    ["LookupCellModel", "PyBaMM DFN (Chen2020)"],
    index=0,
)

_dfn_mode = (cell_model_backend == "PyBaMM DFN (Chen2020)")

if _dfn_mode:
    # DFN uses Chen2020 (NCM) built-in parameters — profile selection does not apply
    st.sidebar.info(
        "DFN mode: Cell chemistry is **Chen2020 (NCM, 4.2V)**.\n"
        "Cell profiles (LCO, 4.4V) are ignored.\n"
        "Capacity is set below."
    )
    cellA_profile_name = "Mahimahi_T_25C"  # cosmetic only — not used for DFN electrochemistry
    cellB_profile_name = "Cos_25C"
    dfn_cellA_capacity_ah = st.sidebar.number_input("Cell A Capacity [Ah] (DFN)", min_value=0.1, max_value=20.0, value=3.0, step=0.1)
    dfn_cellB_capacity_ah = st.sidebar.number_input("Cell B Capacity [Ah] (DFN)", min_value=0.1, max_value=20.0, value=2.7, step=0.1)
else:
    cellA_profile_name = st.sidebar.selectbox("Cell A Profile", get_profile_names(), index=0)
    cellB_profile_name = st.sidebar.selectbox("Cell B Profile", get_profile_names(), index=1)
    dfn_cellA_capacity_ah = None
    dfn_cellB_capacity_ah = None

# Resistance offsets (added to profile DCIR)
cellA_resistance_mOhm = st.sidebar.slider("Cell A Additional Resistance Offset [mOhm]", 0, 200, 0, 1)
cellB_resistance_mOhm = st.sidebar.slider("Cell B Additional Resistance Offset [mOhm]", 0, 200, 0, 1)
initial_soc_a_pct = st.sidebar.slider("Cell A Initial SOC [%]", 0, 100, 100, 5)
initial_soc_b_pct = st.sidebar.slider("Cell B Initial SOC [%]", 0, 100, 100, 5)
simulation_mode = st.sidebar.radio(
    "Simulation Mode",
    ["Fixed Time Mode", "Full Cycle Mode"],
)
if simulation_mode == "Fixed Time Mode":
    cycle_pattern = "Fixed Time"
    sim_duration = st.sidebar.slider("Sim Duration [s]", 10.0, 200.0, 120.0, 10.0)
    max_cycle_time = None
    cycle_count = 1
    alternate_charge_discharge = False
    full_cycle_count_requested = 1
    event_count_requested = 1
    soc_lower_bound = 0.0
    soc_upper_bound = 100.0
    charge_voltage_target_v = 4.15
    discharge_voltage_cutoff_v = 2.50
    cv_safety_timeout_s = 43200.0
else:
    sim_duration = None
    max_cycle_time = st.sidebar.slider("Max Cycle Time [s]", 100.0, 200000.0, 20000.0, 100.0)
    soc_window = st.sidebar.slider("SOC Window [%]", 0, 100, (0, 100), 1)
    soc_lower_bound = float(soc_window[0])
    soc_upper_bound = float(soc_window[1])
    cycle_pattern = st.sidebar.radio(
        "Cycle Pattern",
        ["Single Direction", "Charge/Discharge Continuous"],
    )
    if cycle_pattern == "Charge/Discharge Continuous":
        cycle_count = st.sidebar.slider("Cycle Count", 2, 2000, 6, 1)
        alternate_charge_discharge = True
        full_cycle_count_requested = int(cycle_count)
        event_count_requested = int(full_cycle_count_requested * 2)
        st.sidebar.caption(
            f"Cycle Count is interpreted as full cycles. "
            f"Execution will run {event_count_requested} events (charge/discharge legs). "
            "Start direction follows Pack Current Direction."
        )
    else:
        cycle_count = 1
        alternate_charge_discharge = False
        full_cycle_count_requested = 1
        event_count_requested = 1
    charge_voltage_target_v = st.sidebar.number_input(
        "Charge Voltage Target [V]",
        min_value=3.50,
        max_value=4.30,
        value=4.15,
        step=0.01,
        format="%.2f",
    )
    discharge_voltage_cutoff_v = st.sidebar.number_input(
        "Discharge Voltage Cutoff [V]",
        min_value=2.00,
        max_value=3.50,
        value=2.50,
        step=0.01,
        format="%.2f",
    )
    cv_safety_timeout_s = st.sidebar.number_input(
        "CV Safety Timeout [s]",
        min_value=1800.0,
        max_value=172800.0,
        value=43200.0,
        step=600.0,
        format="%.0f",
    )
    st.sidebar.caption(f"Cycle termination bounds: {soc_lower_bound:.0f}% ~ {soc_upper_bound:.0f}%")
    if cv_safety_timeout_s > max_cycle_time:
        st.sidebar.caption(
            f"Note: Max Cycle Time ({max_cycle_time:.0f}s) is lower than CV Safety Timeout ({cv_safety_timeout_s:.0f}s), "
            "so cycle may terminate by max-cycle-time first."
        )

derived_charge_voltage_limit_v = derive_charge_voltage_limit(float(charge_voltage_target_v))

# Display controls should not trigger simulation rerun; they only filter stored results.
prev_result = st.session_state.get("simulation_result")
if prev_result and getattr(prev_result, "cycle_index_trace", None):
    viewer_max_cycles = int(max(prev_result.cycle_index_trace))
else:
    viewer_max_cycles = max(1, event_count_requested)

st.sidebar.markdown("**Long Cycle Viewer**")
display_mode = st.sidebar.radio(
    "Display Mode",
    ["Full History", "Last N Cycles", "Custom Cycle Range"],
)
if display_mode == "Last N Cycles":
    if viewer_max_cycles <= 1:
        last_n_cycles = 1
        st.sidebar.caption("Last N Cycles is fixed to 1 until more cycle data is available.")
    else:
        last_n_cycles = st.sidebar.slider(
            "Last N Cycles",
            1,
            viewer_max_cycles,
            min(20, viewer_max_cycles),
            1,
        )
else:
    last_n_cycles = None

if display_mode == "Custom Cycle Range":
    cycle_window_start = st.sidebar.number_input(
        "Cycle Window Start",
        min_value=1,
        max_value=max(1, viewer_max_cycles),
        value=max(1, viewer_max_cycles - 30),
        step=1,
    )
    cycle_window_end = st.sidebar.number_input(
        "Cycle Window End",
        min_value=int(cycle_window_start),
        max_value=max(1, viewer_max_cycles),
        value=max(int(cycle_window_start), viewer_max_cycles),
        step=1,
    )
else:
    cycle_window_start = 1
    cycle_window_end = max(1, viewer_max_cycles)

if cell_model_backend == "PyBaMM DFN (Chen2020)":
    st.sidebar.markdown("**DFN Validation**")
    run_dfn_sensitivity_test = st.sidebar.checkbox("Run DFN Sensitivity Test", value=False)
    dfn_cell_b_ambient_temp_c = st.sidebar.slider("Cell B DFN Ambient Temperature [°C]", 0.0, 80.0, 25.0, 0.5)
    dfn_cell_b_ambient_temp_k = dfn_cell_b_ambient_temp_c + 273.15  # Convert to Kelvin
    current_sharing_source = st.sidebar.radio(
        "Current Sharing Source",
        ["Placeholder Resistance", "DFN Effective Resistance"],
    )
else:
    run_dfn_sensitivity_test = False
    dfn_cell_b_ambient_temp_c = 25.0
    dfn_cell_b_ambient_temp_k = dfn_cell_b_ambient_temp_c + 273.15  # Convert to Kelvin
    current_sharing_source = "Placeholder Resistance"

st.sidebar.markdown("**Simulation Execution**")
run_simulation_clicked = st.sidebar.button("Run Simulation", type="primary")

# Convert units for internal use
cellA_profile = CELL_PROFILES[cellA_profile_name]
cellB_profile = CELL_PROFILES[cellB_profile_name]

cellA_resistance = cellA_resistance_mOhm / 1000.0  # mOhm -> Ohm
cellB_resistance = cellB_resistance_mOhm / 1000.0  # mOhm -> Ohm
# DFN mode: use user-specified capacity (Chen2020 NCM); LookupModel: use profile capacity (LCO)
if _dfn_mode:
    cellA_capacity_ah = float(dfn_cellA_capacity_ah)
    cellB_capacity_ah = float(dfn_cellB_capacity_ah)
else:
    cellA_capacity_ah = float(cellA_profile["capacity_ah"])
    cellB_capacity_ah = float(cellB_profile["capacity_ah"])
cellA_capacity_mah = cellA_capacity_ah * 1000.0
cellB_capacity_mah = cellB_capacity_ah * 1000.0
pack_capacity_ah = cellA_capacity_ah + cellB_capacity_ah
pack_capacity_mah = pack_capacity_ah * 1000.0
pack_1c_current_a = pack_capacity_ah
pack_c_rate = pack_c_rate_magnitude * (1.0 if current_mode == "Discharge" else -1.0)
pack_current = pack_c_rate * pack_1c_current_a
pack_current_mA = int(round(pack_current * 1000.0))

# Directional available charge reference from initial SOC (ideal Ah, before cutoff effects).
if current_mode == "Discharge":
    available_pack_ah = (cellA_capacity_ah * initial_soc_a_pct / 100.0) + (cellB_capacity_ah * initial_soc_b_pct / 100.0)
else:
    available_pack_ah = (cellA_capacity_ah * (100.0 - initial_soc_a_pct) / 100.0) + (cellB_capacity_ah * (100.0 - initial_soc_b_pct) / 100.0)
available_pack_mah = available_pack_ah * 1000.0
cellA_dcir_table = list(cellA_profile["soc_dcir_ohm"])
cellB_dcir_table = list(cellB_profile["soc_dcir_ohm"])

st.sidebar.caption(f"Cell A Capacity Auto-Loaded: {cellA_capacity_mah:.0f} mAh")
st.sidebar.caption(f"Cell B Capacity Auto-Loaded: {cellB_capacity_mah:.0f} mAh")
st.sidebar.markdown("**Pack Capacity Reference**")
st.sidebar.caption(f"Nominal Pack Capacity (A+B): {pack_capacity_ah:.3f} Ah ({pack_capacity_mah:.0f} mAh)")
st.sidebar.caption(f"Pack 1C Current: {pack_1c_current_a:.3f} A")
st.sidebar.caption(f"Applied Pack C-rate: {pack_c_rate:+.3f} C")
st.sidebar.caption(f"Applied Pack Current: {pack_current:+.3f} A ({pack_current_mA:+d} mA)")
st.sidebar.caption(f"Initial available ({current_mode}) charge: {available_pack_ah:.3f} Ah ({available_pack_mah:.0f} mAh)")

if cell_model_backend == "PyBaMM DFN (Chen2020)":
    st.markdown("---")
    st.subheader("PyBaMM Backend: Profile Parameter Mapping")
    st.caption("When backend is PyBaMM DFN (Chen2020), the following profile fields are used or ignored.")

    st.table(
        [
            {
                "Profile Field": "name",
                "Cell A": "ignored (display label only)",
                "Cell B": "ignored (display label only)",
            },
            {
                "Profile Field": "capacity_ah",
                "Cell A": "used -> capacity_ah",
                "Cell B": "used -> capacity_ah",
            },
            {
                "Profile Field": "soc_dcir_ohm",
                "Cell A": "ignored",
                "Cell B": "ignored",
            },
        ]
    )

    st.caption("Exact constructor path used for PyBaMMCellModel")
    st.code(
        "\n".join(
            [
                f"cellA_model = PyBaMMCellModel(capacity_ah={cellA_capacity_ah:.6f}, initial_soc_pct={initial_soc_a_pct:.1f}, resistance_offset_ohm={cellA_resistance:.6f}, parameter_set=\"Chen2020\")",
                f"cellB_model = PyBaMMCellModel(capacity_ah={cellB_capacity_ah:.6f}, initial_soc_pct={initial_soc_b_pct:.1f}, resistance_offset_ohm={cellB_resistance:.6f}, parameter_set=\"Chen2020\")",
            ]
        ),
        language="python",
    )

# Calculate initial resistance components for display
if cell_model_backend == "LookupCellModel":
    cellA_preview_model = LookupCellModel(
        capacity_ah=cellA_capacity_ah,
        initial_soc_pct=initial_soc_a_pct,
        resistance_offset_ohm=cellA_resistance,
        soc_dcir_table=cellA_dcir_table,
    )
    cellB_preview_model = LookupCellModel(
        capacity_ah=cellB_capacity_ah,
        initial_soc_pct=initial_soc_b_pct,
        resistance_offset_ohm=cellB_resistance,
        soc_dcir_table=cellB_dcir_table,
    )
else:
    _preview_overrides = apply_derived_upper_voltage_cutoff(
        parameter_overrides=None,
        charge_voltage_target_v=float(charge_voltage_target_v),
    )
    cellA_preview_model = PyBaMMCellModel(
        capacity_ah=cellA_capacity_ah,
        initial_soc_pct=initial_soc_a_pct,
        resistance_offset_ohm=cellA_resistance,
        parameter_set="Chen2020",
        parameter_overrides=_preview_overrides,
    )
    cellB_preview_model = PyBaMMCellModel(
        capacity_ah=cellB_capacity_ah,
        initial_soc_pct=initial_soc_b_pct,
        resistance_offset_ohm=cellB_resistance,
        parameter_set="Chen2020",
        parameter_overrides=_preview_overrides,
    )

initial_total_a_mohm = cellA_preview_model.get_resistance() * 1000.0
initial_total_b_mohm = cellB_preview_model.get_resistance() * 1000.0
initial_model_r_a = initial_total_a_mohm - cellA_resistance_mOhm
initial_model_r_b = initial_total_b_mohm - cellB_resistance_mOhm
total_r_a = initial_total_a_mohm
total_r_b = initial_total_b_mohm

st.markdown("---")
st.subheader("Cell Resistance Breakdown")
rcol1, rcol2 = st.columns(2)

with rcol1:
    st.markdown(f"**Cell A ({cellA_profile_name})**")
    st.write(f"Model R @{initial_soc_a_pct:.0f}%: {initial_model_r_a:.1f} mΩ")
    st.write(f"Offset (slider): {cellA_resistance_mOhm:.1f} mΩ")
    st.write(f"**Total: {total_r_a:.1f} mΩ**")

with rcol2:
    st.markdown(f"**Cell B ({cellB_profile_name})**")
    st.write(f"Model R @{initial_soc_b_pct:.0f}%: {initial_model_r_b:.1f} mΩ")
    st.write(f"Offset (slider): {cellB_resistance_mOhm:.1f} mΩ")
    st.write(f"**Total: {total_r_b:.1f} mΩ**")

st.write("CurrentSource -> ParallelPackBlock")

def _build_pack_system(current_sharing_source_mode: str, cell_b_parameter_overrides: dict | None = None):
    """Build one simulation system for a given current-sharing source."""
    current_source_local = CurrentSource(current=pack_current)
    if cell_model_backend == "LookupCellModel":
        cellA_model_local = LookupCellModel(
            capacity_ah=cellA_capacity_ah,
            initial_soc_pct=initial_soc_a_pct,
            resistance_offset_ohm=cellA_resistance,
            soc_dcir_table=cellA_dcir_table,
        )
        cellB_model_local = LookupCellModel(
            capacity_ah=cellB_capacity_ah,
            initial_soc_pct=initial_soc_b_pct,
            resistance_offset_ohm=cellB_resistance,
            soc_dcir_table=cellB_dcir_table,
        )
    else:
        cell_a_parameter_overrides = apply_derived_upper_voltage_cutoff(
            parameter_overrides=None,
            charge_voltage_target_v=float(charge_voltage_target_v),
        )
        cell_b_merged_overrides = apply_derived_upper_voltage_cutoff(
            parameter_overrides=cell_b_parameter_overrides,
            charge_voltage_target_v=float(charge_voltage_target_v),
        )
        cellA_model_local = PyBaMMCellModel(
            capacity_ah=cellA_capacity_ah,
            initial_soc_pct=initial_soc_a_pct,
            resistance_offset_ohm=cellA_resistance,
            parameter_set="Chen2020",
            parameter_overrides=cell_a_parameter_overrides,
        )
        cellB_model_local = PyBaMMCellModel(
            capacity_ah=cellB_capacity_ah,
            initial_soc_pct=initial_soc_b_pct,
            resistance_offset_ohm=cellB_resistance,
            parameter_set="Chen2020",
            parameter_overrides=cell_b_merged_overrides,
        )
    parallel_pack_local = ParallelPackBlock(
        cell_a=cellA_model_local,
        cell_b=cellB_model_local,
        current_sharing_source=current_sharing_source_mode,
    )
    connections_local = [Connection(current_source_local[0], parallel_pack_local[0])]
    blocks_local = [current_source_local, parallel_pack_local]
    return current_source_local, parallel_pack_local, connections_local, blocks_local


current_source, parallel_pack, connections, blocks = _build_pack_system(current_sharing_source)

dt = 1.0
simulation_signature = {
    "cellA_profile_name": cellA_profile_name,
    "cellB_profile_name": cellB_profile_name,
    "cellA_resistance_mOhm": cellA_resistance_mOhm,
    "cellB_resistance_mOhm": cellB_resistance_mOhm,
    "initial_soc_a_pct": initial_soc_a_pct,
    "initial_soc_b_pct": initial_soc_b_pct,
    "simulation_mode": simulation_mode,
    "sim_duration": sim_duration,
    "max_cycle_time": max_cycle_time,
    "soc_lower_bound": soc_lower_bound,
    "soc_upper_bound": soc_upper_bound,
    "charge_voltage_target_v": charge_voltage_target_v,
    "charge_voltage_limit_v": derived_charge_voltage_limit_v,
    "upper_voltage_cutoff_v": float(charge_voltage_target_v) + 0.10,
    "discharge_voltage_cutoff_v": discharge_voltage_cutoff_v,
    "cv_safety_timeout_s": cv_safety_timeout_s,
    "cycle_pattern": cycle_pattern,
    "cell_model_backend": cell_model_backend,
    "current_mode": current_mode,
    "pack_c_rate_magnitude": pack_c_rate_magnitude,
    "pack_current": pack_current,
    "cycle_count": cycle_count,
    "full_cycle_count_requested": full_cycle_count_requested,
    "event_count_requested": event_count_requested,
    "alternate_charge_discharge": alternate_charge_discharge,
    "run_dfn_sensitivity_test": run_dfn_sensitivity_test,
    "dfn_cell_b_ambient_temp_k": dfn_cell_b_ambient_temp_k,
    "current_sharing_source": current_sharing_source,
}


def _print_dfn_execution_diagnostics(cell_label, cell_model, sim_result, soc_trace, v_trace):
    """Console diagnostics to verify DFN state progression (no UI output)."""
    if not hasattr(cell_model, "get_dfn_debug_snapshot"):
        return

    dbg = cell_model.get_dfn_debug_snapshot()
    solution_ids = dbg.get("solution_ids", [])

    print(f"[DFN DIAG][{cell_label}] Initial voltage: {dbg.get('initial_voltage', float('nan')):.6f} V")
    print(f"[DFN DIAG][{cell_label}] Final voltage: {dbg.get('final_voltage', float('nan')):.6f} V")
    print(f"[DFN DIAG][{cell_label}] DFN solver steps executed: {dbg.get('step_count', 0)}")
    print(f"[DFN DIAG][{cell_label}] Solution object changes over time: {dbg.get('solution_changes', False)}")
    print(f"[DFN DIAG][{cell_label}] extract_voltage() returns different values: {dbg.get('extract_voltage_changes', False)}")
    if v_trace:
        print(f"[DFN DIAG][{cell_label}] min(voltage_trace)={min(v_trace):.6f}, max(voltage_trace)={max(v_trace):.6f}")

    for cycle_num in (1, 50, 100):
        idx_candidates = [i for i, cidx in enumerate(sim_result.cycle_index_trace) if int(cidx) == cycle_num]
        if not idx_candidates:
            print(f"[DFN DIAG][{cell_label}] Cycle {cycle_num}: SOC=N/A Voltage=N/A Solution id=N/A")
            continue
        i0 = idx_candidates[0]
        soc_val = float(soc_trace[i0]) if i0 < len(soc_trace) else float("nan")
        v_val = float(v_trace[i0]) if i0 < len(v_trace) else float("nan")
        sid = solution_ids[i0] if i0 < len(solution_ids) else "N/A"
        print(f"[DFN DIAG][{cell_label}] Cycle {cycle_num}: SOC={soc_val:.6f} Voltage={v_val:.6f} Solution id={sid}")

cached_signature = st.session_state.get("simulation_input_signature")
sim_result = st.session_state.get("simulation_result")
config_is_stale = sim_result is not None and cached_signature is not None and cached_signature != simulation_signature

if run_simulation_clicked:
    with st.spinner("Running simulation..."):
        import time
        _sim_start_time = time.perf_counter()
        print("=== SIMULATION START ===")
        print(f"Timestamp: {datetime.now().isoformat(timespec='seconds')}")
        print(f"Full Cycle Count Requested: {full_cycle_count_requested}")
        print(f"Event Count To Execute: {event_count_requested}")
        print(f"Display Mode: {display_mode}")
        runtime_sim_config = SimulationConfig(
            charge_voltage_target_v=float(charge_voltage_target_v),
            charge_voltage_limit_v=float(derived_charge_voltage_limit_v),
            cv_entry_v_per_cell=float(charge_voltage_target_v),
            safety_max_cell_v=float(derived_charge_voltage_limit_v),
            discharge_voltage_cutoff_v=float(discharge_voltage_cutoff_v),
            cv_safety_timeout_s=float(cv_safety_timeout_s),
        )
        sharing_compare_results = None
        if cell_model_backend == "PyBaMM DFN (Chen2020)":
            try:
                sharing_compare_results = {}
                sharing_compare_packs = {}
                for sharing_mode in ["Placeholder Resistance", "DFN Effective Resistance"]:
                    cs_mode, pack_mode, conns_mode, blocks_mode = _build_pack_system(sharing_mode)
                    sharing_compare_results[sharing_mode] = run_simulation(
                        blocks=blocks_mode,
                        connections=conns_mode,
                        current_source=cs_mode,
                        parallel_pack=pack_mode,
                        dt=dt,
                        simulation_mode=simulation_mode,
                        sim_duration=sim_duration,
                        max_cycle_time=max_cycle_time,
                        pack_current=pack_current,
                        cycle_count=cycle_count,
                        alternate_charge_discharge=alternate_charge_discharge,
                        soc_lower_bound=soc_lower_bound,
                        soc_upper_bound=soc_upper_bound,
                        rest_duration_s=1800.0,
                        sim_config=runtime_sim_config,
                    )
                    sharing_compare_packs[sharing_mode] = pack_mode
                sim_result = sharing_compare_results[current_sharing_source]
                parallel_pack = sharing_compare_packs[current_sharing_source]
            except ValueError as exc:
                st.error(str(exc))
                st.stop()
        else:
            try:
                sim_result = run_simulation(
                    blocks=blocks,
                    connections=connections,
                    current_source=current_source,
                    parallel_pack=parallel_pack,
                    dt=dt,
                    simulation_mode=simulation_mode,
                    sim_duration=sim_duration,
                    max_cycle_time=max_cycle_time,
                    pack_current=pack_current,
                    cycle_count=cycle_count,
                    alternate_charge_discharge=alternate_charge_discharge,
                    soc_lower_bound=soc_lower_bound,
                    soc_upper_bound=soc_upper_bound,
                    rest_duration_s=1800.0,
                    sim_config=runtime_sim_config,
                )
            except ValueError as exc:
                st.error(str(exc))
                st.stop()

        st.session_state["simulation_result"] = sim_result
        st.session_state["simulation_input_signature"] = simulation_signature
        st.session_state["simulation_timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state["simulation_run_counter"] = int(st.session_state.get("simulation_run_counter", 0)) + 1
        st.session_state["runtime_parallel_pack"] = parallel_pack
        st.session_state["sharing_compare_results"] = sharing_compare_results
        config_is_stale = False

        # Generate standardized experiment report
        try:
            import time
            _sim_elapsed_s = time.perf_counter() - _sim_start_time
            
            _report = ExperimentReport(
                sim_result=sim_result,
                sim_config=runtime_sim_config,
                pack_current=pack_current,
                capacity_a_ah=cellA_capacity_ah,
                capacity_b_ah=cellB_capacity_ah,
                cell_model_backend=cell_model_backend,
                runtime_wall_s=_sim_elapsed_s,
                experiment_name=f"run_{st.session_state['simulation_run_counter']}",
            )
            _report_ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            _report_dir = Path("scripts/output") / f"experiment_report_{_report_ts}_run{st.session_state['simulation_run_counter']}"
            _report_paths = _report.save(str(_report_dir))
            st.session_state["experiment_report_paths"] = _report_paths
            st.session_state["experiment_report_markdown"] = _report.to_markdown()
            st.success(f"✅ Experiment report generated: {_report_dir.name}/")
        except Exception as _report_err:
            st.warning(f"Could not generate experiment report: {_report_err}")

        # [DIAGNOSTIC] Cache simulation for offline analysis
        try:
            cache_file = "/tmp/pathsim_last_simulation.pkl"
            # Will be updated again after cycle_metrics are computed
            with open(cache_file, "wb") as f:
                pickle.dump({
                    "sim_result": sim_result,
                    "stored_signature": simulation_signature,
                    "cycle_evolution_records": [],  # Will be updated later
                    "timestamp": datetime.now().isoformat(),
                }, f)
        except Exception as cache_err:
            print(f"[Warning] Could not save diagnostic cache: {cache_err}")

        if cell_model_backend == "PyBaMM DFN (Chen2020)":
            _print_dfn_execution_diagnostics(
                cell_label="Cell A",
                cell_model=parallel_pack.cell_a,
                sim_result=sim_result,
                soc_trace=sim_result.soc_a_trace,
                v_trace=sim_result.va_trace,
            )
            _print_dfn_execution_diagnostics(
                cell_label="Cell B",
                cell_model=parallel_pack.cell_b,
                sim_result=sim_result,
                soc_trace=sim_result.soc_b_trace,
                v_trace=sim_result.vb_trace,
            )

        if run_dfn_sensitivity_test and cell_model_backend == "PyBaMM DFN (Chen2020)":
            sens_current_source, sens_pack, sens_connections, sens_blocks = _build_pack_system(
                current_sharing_source,
                cell_b_parameter_overrides={"Ambient temperature [K]": dfn_cell_b_ambient_temp_k},
            )

            sensitivity_result = run_simulation(
                blocks=sens_blocks,
                connections=sens_connections,
                current_source=sens_current_source,
                parallel_pack=sens_pack,
                dt=dt,
                simulation_mode=simulation_mode,
                sim_duration=sim_duration,
                max_cycle_time=max_cycle_time,
                pack_current=pack_current,
                cycle_count=cycle_count,
                alternate_charge_discharge=alternate_charge_discharge,
                soc_lower_bound=soc_lower_bound,
                soc_upper_bound=soc_upper_bound,
                sim_config=runtime_sim_config,
            )
            st.session_state["dfn_sensitivity_result"] = sensitivity_result
        else:
            st.session_state["dfn_sensitivity_result"] = None

if sim_result is None:
    st.info("No simulation result yet. Configure inputs, then click Run Simulation.")
    st.stop()
    raise SystemExit(0)

time_trace = sim_result.time_trace
ia_trace = sim_result.ia_trace
ib_trace = sim_result.ib_trace
va_trace = sim_result.va_trace
vb_trace = sim_result.vb_trace
soc_a_trace = sim_result.soc_a_trace
soc_b_trace = sim_result.soc_b_trace
cycle_index_trace = sim_result.cycle_index_trace
stop_reason = sim_result.stop_reason
parallel_pack = st.session_state.get("runtime_parallel_pack", parallel_pack)

if not time_trace:
    st.warning("No simulation data generated. Check simulation settings.")
    st.stop()

if cycle_index_trace:
    total_cycles_run = int(max(cycle_index_trace))
else:
    total_cycles_run = int(max(1, sim_result.completed_cycles))

if display_mode == "Full History":
    cycle_window_start = 1
    cycle_window_end = total_cycles_run
elif display_mode == "Last N Cycles":
    cycle_window_end = total_cycles_run
    cycle_window_start = max(1, cycle_window_end - int(last_n_cycles) + 1)
else:
    cycle_window_start = max(1, min(int(cycle_window_start), total_cycles_run))
    cycle_window_end = max(cycle_window_start, min(int(cycle_window_end), total_cycles_run))

filtered_idx = [
    i
    for i, cycle_idx in enumerate(cycle_index_trace)
    if int(cycle_window_start) <= int(cycle_idx) <= int(cycle_window_end)
]

if not filtered_idx:
    st.warning("Selected cycle window has no data points. Adjust cycle window range.")
    st.stop()

disp_time_trace = [time_trace[i] for i in filtered_idx]
disp_ia_trace = [ia_trace[i] for i in filtered_idx]
disp_ib_trace = [ib_trace[i] for i in filtered_idx]
disp_va_trace = [va_trace[i] for i in filtered_idx]
disp_vb_trace = [vb_trace[i] for i in filtered_idx]
disp_soc_a_trace = [soc_a_trace[i] for i in filtered_idx]
disp_soc_b_trace = [soc_b_trace[i] for i in filtered_idx]
disp_cycle_trace = [cycle_index_trace[i] for i in filtered_idx]

stored_signature = st.session_state.get("simulation_input_signature", {})
simulation_run_counter = int(st.session_state.get("simulation_run_counter", 0))
simulation_timestamp = st.session_state.get("simulation_timestamp", "-")
full_cycles_requested = int(stored_signature.get("full_cycle_count_requested", stored_signature.get("cycle_count", 1)))
events_requested = int(stored_signature.get("event_count_requested", full_cycles_requested))
events_executed = int(getattr(sim_result, "event_count_executed", sim_result.completed_cycles))
full_cycles_completed = int(
    getattr(
        sim_result,
        "full_cycles_completed",
        (events_executed // 2) if bool(stored_signature.get("alternate_charge_discharge", False)) else events_executed,
    )
)

if config_is_stale:
    st.warning("Simulation configuration has changed.\nPress Run Simulation to update results.")

st.markdown("---")
st.subheader("Simulation Metadata")
mcol1, mcol2, mcol3, mcol4 = st.columns(4)
mcol1.metric("Simulation Run #", f"{simulation_run_counter}")
mcol2.metric("Generated", simulation_timestamp)
mcol3.metric("Full Cycles", f"{full_cycles_completed}/{full_cycles_requested}")
mcol4.metric("Events", f"{events_executed}/{events_requested}")
st.caption(
    f"Simulation Mode: {stored_signature.get('simulation_mode', simulation_mode)} | "
    f"Backend: {stored_signature.get('cell_model_backend', cell_model_backend)} | "
    f"Cell A Profile: {stored_signature.get('cellA_profile_name', cellA_profile_name)} | "
    f"Cell B Profile: {stored_signature.get('cellB_profile_name', cellB_profile_name)}"
)

# Display experiment report if available
if "experiment_report_markdown" in st.session_state:
    st.markdown("---")
    st.subheader("📋 Experiment Report")
    with st.expander("View Full Report", expanded=False):
        st.markdown(st.session_state["experiment_report_markdown"])
    
    report_paths = st.session_state.get("experiment_report_paths", {})
    if report_paths:
        rcol1, rcol2 = st.columns(2)
        with rcol1:
            if report_paths.get("markdown"):
                st.caption(f"📄 Markdown: `{Path(report_paths['markdown']).name}`")
        with rcol2:
            if report_paths.get("json"):
                st.caption(f"📊 JSON: `{Path(report_paths['json']).name}`")
    
    # Display SOH aging curve if we have cycle data
    try:
        report_obj = st.session_state.get("_last_report_obj")
        if report_obj is None and "simulation_result" in st.session_state:
            # Create report object to access SOH data
            report_obj = ExperimentReport(
                sim_result=st.session_state["simulation_result"],
                sim_config=SimulationConfig(
                    charge_voltage_target_v=float(stored_signature.get("charge_voltage_target_v", 4.15)),
                    charge_voltage_limit_v=float(
                        stored_signature.get(
                            "charge_voltage_limit_v",
                            derive_charge_voltage_limit(float(stored_signature.get("charge_voltage_target_v", 4.15))),
                        )
                    ),
                    discharge_voltage_cutoff_v=float(stored_signature.get("discharge_voltage_cutoff_v", 2.5)),
                    cv_safety_timeout_s=float(stored_signature.get("cv_safety_timeout_s", 43200.0)),
                ),
                pack_current=float(stored_signature.get("pack_current", pack_current)),
                capacity_a_ah=float(stored_signature.get("cellA_capacity_ah", cellA_capacity_ah) if "cellA_capacity_ah" in stored_signature else cellA_capacity_ah),
                capacity_b_ah=float(stored_signature.get("cellB_capacity_ah", cellB_capacity_ah) if "cellB_capacity_ah" in stored_signature else cellB_capacity_ah),
                cell_model_backend=str(stored_signature.get("cell_model_backend", cell_model_backend)),
                runtime_wall_s=0.0,
                experiment_name="",
            )
            st.session_state["_last_report_obj"] = report_obj
        else:
            report_obj = st.session_state.get("_last_report_obj")
        
        if report_obj:
            soh_data = report_obj.get_full_cycle_soh_data()
            if soh_data and len(soh_data) > 0:
                st.markdown("---")
                st.subheader("📊 SOH Aging Curve")
                
                # Extract SOH data
                cycles = [d["full_cycle_num"] for d in soh_data]
                soh_pack = [d["soh_pack_pct"] for d in soh_data]
                soh_a = [d["soh_a_pct"] for d in soh_data]
                soh_b = [d["soh_b_pct"] for d in soh_data]
                
                # Create plot
                fig, ax = plt.subplots(figsize=(10, 5))
                
                ax.plot(cycles, soh_pack, marker='o', linewidth=2, label="Pack SOH", color="#1f77b4")
                if any(v is not None for v in soh_a):
                    ax.plot(cycles, soh_a, marker='s', linewidth=1.5, label="Cell A SOH", color="#ff7f0e", alpha=0.7)
                if any(v is not None for v in soh_b):
                    ax.plot(cycles, soh_b, marker='^', linewidth=1.5, label="Cell B SOH", color="#2ca02c", alpha=0.7)
                
                ax.set_xlabel("Full Cycle", fontsize=12, fontweight='bold')
                ax.set_ylabel("SOH (%)", fontsize=12, fontweight='bold')
                ax.set_title("Battery SOH vs Full Cycle", fontsize=14, fontweight='bold')
                ax.grid(True, alpha=0.3)
                ax.legend(loc='best', fontsize=10)
                ax.set_ylim([min(95, min([v for v in soh_pack if v is not None] or [100])) - 5, 105])
                
                st.pyplot(fig)
    except Exception as e:
        st.caption(f"⚠️ Could not plot SOH curve: {e}")

ia_final = float(ia_trace[-1])
ib_final = float(ib_trace[-1])
soc_a_final = float(soc_a_trace[-1])
soc_b_final = float(soc_b_trace[-1])


def _linearity_metrics(x_trace, y_trace):
    """Return linear-fit quality metrics: r2, mae, max_abs_error, y_range."""
    n = min(len(x_trace), len(y_trace))
    if n < 2:
        return float("nan"), float("nan"), float("nan"), float("nan")

    x = [float(v) for v in x_trace[:n]]
    y = [float(v) for v in y_trace[:n]]

    x_mean = sum(x) / n
    y_mean = sum(y) / n
    var_x = sum((xi - x_mean) ** 2 for xi in x)
    if var_x <= 1e-18:
        return float("nan"), float("nan"), float("nan"), max(y) - min(y)

    cov_xy = sum((xi - x_mean) * (yi - y_mean) for xi, yi in zip(x, y))
    slope = cov_xy / var_x
    intercept = y_mean - slope * x_mean

    y_hat = [slope * xi + intercept for xi in x]
    abs_err = [abs(yi - yhi) for yi, yhi in zip(y, y_hat)]
    mae = sum(abs_err) / n
    max_abs_error = max(abs_err)
    ss_res = sum((yi - yhi) ** 2 for yi, yhi in zip(y, y_hat))
    ss_tot = sum((yi - y_mean) ** 2 for yi in y)
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 1e-18 else float("nan")
    y_range = max(y) - min(y)
    return r2, mae, max_abs_error, y_range

if cell_model_backend == "PyBaMM DFN (Chen2020)":
    st.markdown("---")
    st.subheader("DFN Debug Panel")

    ra_placeholder = float(parallel_pack.cell_a.get_resistance())
    rb_placeholder = float(parallel_pack.cell_b.get_resistance())
    if hasattr(parallel_pack.cell_a, "get_effective_resistance"):
        ra_effective = float(parallel_pack.cell_a.get_effective_resistance(current=ia_final))
    else:
        ra_effective = ra_placeholder
    if hasattr(parallel_pack.cell_b, "get_effective_resistance"):
        rb_effective = float(parallel_pack.cell_b.get_effective_resistance(current=ib_final))
    else:
        rb_effective = rb_placeholder

    dcol1, dcol2 = st.columns(2)
    with dcol1:
        st.markdown("**Cell A**")
        st.write(f"SOC: {soc_a_final:.3f} %")
        st.write(f"Terminal Voltage: {va_trace[-1]:.4f} V")
        st.write(f"Placeholder Resistance: {ra_placeholder:.6f} Ohm")
        st.write(f"DFN Effective Resistance: {ra_effective:.6f} Ohm")
        st.write(f"Current: {ia_final:.4f} A")
    with dcol2:
        st.markdown("**Cell B**")
        st.write(f"SOC: {soc_b_final:.3f} %")
        st.write(f"Terminal Voltage: {vb_trace[-1]:.4f} V")
        st.write(f"Placeholder Resistance: {rb_placeholder:.6f} Ohm")
        st.write(f"DFN Effective Resistance: {rb_effective:.6f} Ohm")
        st.write(f"Current: {ib_final:.4f} A")

    cycle_snapshot_targets = [1, 50, 100]
    snapshot_rows = []
    for cycle_num in cycle_snapshot_targets:
        idx_candidates = [i for i, cidx in enumerate(cycle_index_trace) if int(cidx) == cycle_num]
        if idx_candidates:
            i0 = idx_candidates[0]
            i1 = idx_candidates[-1]
            va_cycle = [va_trace[i] for i in idx_candidates]
            vb_cycle = [vb_trace[i] for i in idx_candidates]
            snapshot_rows.append(
                {
                    "Cycle": cycle_num,
                    "Cell": "A",
                    "Start Voltage [V]": f"{va_trace[i0]:.4f}",
                    "End Voltage [V]": f"{va_trace[i1]:.4f}",
                    "Min Voltage [V]": f"{min(va_cycle):.4f}",
                    "Max Voltage [V]": f"{max(va_cycle):.4f}",
                }
            )
            snapshot_rows.append(
                {
                    "Cycle": cycle_num,
                    "Cell": "B",
                    "Start Voltage [V]": f"{vb_trace[i0]:.4f}",
                    "End Voltage [V]": f"{vb_trace[i1]:.4f}",
                    "Min Voltage [V]": f"{min(vb_cycle):.4f}",
                    "Max Voltage [V]": f"{max(vb_cycle):.4f}",
                }
            )
            print(
                f"[DFN Cycle Snapshot] Cycle {cycle_num}: "
                f"V_A start/end/min/max {va_trace[i0]:.4f}/{va_trace[i1]:.4f}/{min(va_cycle):.4f}/{max(va_cycle):.4f}, "
                f"V_B start/end/min/max {vb_trace[i0]:.4f}/{vb_trace[i1]:.4f}/{min(vb_cycle):.4f}/{max(vb_cycle):.4f}"
            )
        else:
            snapshot_rows.append(
                {
                    "Cycle": cycle_num,
                    "Cell": "A",
                    "Start Voltage [V]": "N/A",
                    "End Voltage [V]": "N/A",
                    "Min Voltage [V]": "N/A",
                    "Max Voltage [V]": "N/A",
                }
            )
            snapshot_rows.append(
                {
                    "Cycle": cycle_num,
                    "Cell": "B",
                    "Start Voltage [V]": "N/A",
                    "End Voltage [V]": "N/A",
                    "Min Voltage [V]": "N/A",
                    "Max Voltage [V]": "N/A",
                }
            )
    if snapshot_rows:
        st.markdown("**DFN Voltage Snapshots (Cycle 1/50/100)**")
        st.table(snapshot_rows)

    st.markdown("**DFN Voltage Validation: Nonlinearity Check (Voltage vs SOC)**")
    r2_a, mae_a, max_err_a, vspan_a = _linearity_metrics(disp_soc_a_trace, disp_va_trace)
    r2_b, mae_b, max_err_b, vspan_b = _linearity_metrics(disp_soc_b_trace, disp_vb_trace)
    rel_err_a = (max_err_a / vspan_a) if vspan_a and vspan_a > 1e-12 else float("nan")
    rel_err_b = (max_err_b / vspan_b) if vspan_b and vspan_b > 1e-12 else float("nan")
    nonlinear_a = rel_err_a > 0.05 if rel_err_a == rel_err_a else False
    nonlinear_b = rel_err_b > 0.05 if rel_err_b == rel_err_b else False
    st.write(
        f"Cell A linear-fit R^2={r2_a:.5f}, MAE={mae_a:.6f} V, MaxErr/Span={rel_err_a:.4f} -> "
        f"{'nonlinear DFN behavior visible' if nonlinear_a else 'near-linear over selected window'}"
    )
    st.write(
        f"Cell B linear-fit R^2={r2_b:.5f}, MAE={mae_b:.6f} V, MaxErr/Span={rel_err_b:.4f} -> "
        f"{'nonlinear DFN behavior visible' if nonlinear_b else 'near-linear over selected window'}"
    )

    sensitivity_result = st.session_state.get("dfn_sensitivity_result")
    if sensitivity_result is not None:
        base_vb_final = float(vb_trace[-1])
        sens_vb_final = float(sensitivity_result.vb_trace[-1]) if sensitivity_result.vb_trace else float("nan")
        common_len = min(len(vb_trace), len(sensitivity_result.vb_trace))
        if common_len > 0:
            mean_abs_v_delta = sum(abs(vb_trace[i] - sensitivity_result.vb_trace[i]) for i in range(common_len)) / common_len
        else:
            mean_abs_v_delta = float("nan")
        st.markdown("**DFN Sensitivity Test (Cell B DFN parameter modified)**")
        st.write(f"Cell B DFN ambient temperature override: {dfn_cell_b_ambient_temp_c:.2f} °C ({dfn_cell_b_ambient_temp_k:.2f} K)")
        st.write(f"Cell B final voltage (base): {base_vb_final:.5f} V")
        st.write(f"Cell B final voltage (modified): {sens_vb_final:.5f} V")
        st.write(f"Mean |Voltage Delta| over trace: {mean_abs_v_delta:.6f} V")

    sharing_compare_results = st.session_state.get("sharing_compare_results")
    if sharing_compare_results and all(
        k in sharing_compare_results for k in ("Placeholder Resistance", "DFN Effective Resistance")
    ):
        base_res = sharing_compare_results["Placeholder Resistance"]
        dfn_res = sharing_compare_results["DFN Effective Resistance"]
        n = min(len(base_res.ia_trace), len(dfn_res.ia_trace))
        if n > 0:
            ia_mae = sum(abs(base_res.ia_trace[i] - dfn_res.ia_trace[i]) for i in range(n)) / n
            ib_mae = sum(abs(base_res.ib_trace[i] - dfn_res.ib_trace[i]) for i in range(n)) / n
        else:
            ia_mae = float("nan")
            ib_mae = float("nan")

        base_soc_gap_final = abs(base_res.soc_a_trace[-1] - base_res.soc_b_trace[-1]) if base_res.soc_a_trace else float("nan")
        dfn_soc_gap_final = abs(dfn_res.soc_a_trace[-1] - dfn_res.soc_b_trace[-1]) if dfn_res.soc_a_trace else float("nan")
        base_v_gap_final = abs(base_res.va_trace[-1] - base_res.vb_trace[-1]) if base_res.va_trace else float("nan")
        dfn_v_gap_final = abs(dfn_res.va_trace[-1] - dfn_res.vb_trace[-1]) if dfn_res.va_trace else float("nan")

        st.markdown("**Current Sharing Source Comparison (Experimental)**")
        st.table(
            [
                {
                    "Metric": "Final IA [A]",
                    "Placeholder Resistance": f"{base_res.ia_trace[-1]:.6f}",
                    "DFN Effective Resistance": f"{dfn_res.ia_trace[-1]:.6f}",
                    "Delta": f"{(dfn_res.ia_trace[-1] - base_res.ia_trace[-1]):.6f}",
                },
                {
                    "Metric": "Final IB [A]",
                    "Placeholder Resistance": f"{base_res.ib_trace[-1]:.6f}",
                    "DFN Effective Resistance": f"{dfn_res.ib_trace[-1]:.6f}",
                    "Delta": f"{(dfn_res.ib_trace[-1] - base_res.ib_trace[-1]):.6f}",
                },
                {
                    "Metric": "Mean |IA Delta| over aligned trace [A]",
                    "Placeholder Resistance": "-",
                    "DFN Effective Resistance": "-",
                    "Delta": f"{ia_mae:.6f}",
                },
                {
                    "Metric": "Mean |IB Delta| over aligned trace [A]",
                    "Placeholder Resistance": "-",
                    "DFN Effective Resistance": "-",
                    "Delta": f"{ib_mae:.6f}",
                },
                {
                    "Metric": "Final SOC Difference |SOC_A-SOC_B| [%]",
                    "Placeholder Resistance": f"{base_soc_gap_final:.6f}",
                    "DFN Effective Resistance": f"{dfn_soc_gap_final:.6f}",
                    "Delta": f"{(dfn_soc_gap_final - base_soc_gap_final):.6f}",
                },
                {
                    "Metric": "Final Voltage Difference |V_A-V_B| [V]",
                    "Placeholder Resistance": f"{base_v_gap_final:.6f}",
                    "DFN Effective Resistance": f"{dfn_v_gap_final:.6f}",
                    "Delta": f"{(dfn_v_gap_final - base_v_gap_final):.6f}",
                },
            ]
        )

ia_final = float(ia_trace[-1])
ib_final = float(ib_trace[-1])
soc_a_final = float(soc_a_trace[-1])
soc_b_final = float(soc_b_trace[-1])
total_cycle_time = float(time_trace[-1])
max_soc_difference = max(abs(a - b) for a, b in zip(soc_a_trace, soc_b_trace))
final_soc_difference = abs(soc_a_final - soc_b_final)
ia_1c = float(cellA_capacity_ah)
ib_1c = float(cellB_capacity_ah)
ca_rate = ia_final / ia_1c
cb_rate = ib_final / ib_1c
ca_trace = [ia / ia_1c for ia in ia_trace]
cb_trace = [ib / ib_1c for ib in ib_trace]
disp_ca_trace = [x / ia_1c for x in disp_ia_trace]
disp_cb_trace = [x / ib_1c for x in disp_ib_trace]
peak_ca_rate = max(abs(x) for x in ca_trace)
peak_cb_rate = max(abs(x) for x in cb_trace)
avg_ca_rate = sum(abs(x) for x in ca_trace) / len(ca_trace)
avg_cb_rate = sum(abs(x) for x in cb_trace) / len(cb_trace)

displayed_cycle_start = int(min(disp_cycle_trace))
displayed_cycle_end = int(max(disp_cycle_trace))
displayed_cycle_count = len(set(int(x) for x in disp_cycle_trace))
window_soc_a_start = float(disp_soc_a_trace[0])
window_soc_a_end = float(disp_soc_a_trace[-1])
window_soc_b_start = float(disp_soc_b_trace[0])
window_soc_b_end = float(disp_soc_b_trace[-1])
window_max_soc_difference = max(abs(a - b) for a, b in zip(disp_soc_a_trace, disp_soc_b_trace))

cycle_to_indices = {}
for src_idx in filtered_idx:
    cidx = int(cycle_index_trace[src_idx])
    cycle_to_indices.setdefault(cidx, []).append(src_idx)
available_cycles_in_window = sorted(cycle_to_indices.keys())


def _estimate_effective_resistance_from_trace(i_trace, v_trace):
    """Estimate local effective resistance from cycle trace via linear fit: R ~= -dV/dI."""
    n = min(len(i_trace), len(v_trace))
    if n < 2:
        return float("nan")
    x = [float(v) for v in i_trace[:n]]
    y = [float(v) for v in v_trace[:n]]
    x_mean = sum(x) / n
    y_mean = sum(y) / n
    var_x = sum((xi - x_mean) ** 2 for xi in x)
    if var_x <= 1e-18:
        i_end = float(x[-1])
        v_end = float(y[-1])
        if abs(i_end) <= 1e-12:
            return float("nan")
        return abs(v_end / i_end)
    cov_xy = sum((xi - x_mean) * (yi - y_mean) for xi, yi in zip(x, y))
    slope = cov_xy / var_x
    return max(-float(slope), 1e-12)


cycle_metrics = []
for cyc in sorted(set(int(c) for c in cycle_index_trace)):
    cyc_indices = [i for i, c in enumerate(cycle_index_trace) if int(c) == cyc]
    if not cyc_indices:
        continue
    i0 = cyc_indices[0]
    i1 = cyc_indices[-1]

    cyc_ia = [ia_trace[i] for i in cyc_indices]
    cyc_ib = [ib_trace[i] for i in cyc_indices]
    cyc_va = [va_trace[i] for i in cyc_indices]
    cyc_vb = [vb_trace[i] for i in cyc_indices]
    cyc_soc_a = [soc_a_trace[i] for i in cyc_indices]
    cyc_soc_b = [soc_b_trace[i] for i in cyc_indices]

    avg_ia = sum(cyc_ia) / len(cyc_ia)
    avg_ib = sum(cyc_ib) / len(cyc_ib)

    eff_ra = _estimate_effective_resistance_from_trace(cyc_ia, cyc_va)
    eff_rb = _estimate_effective_resistance_from_trace(cyc_ib, cyc_vb)

    soc_diff_series = [abs(a - b) for a, b in zip(cyc_soc_a, cyc_soc_b)]
    max_soc_diff_cyc = max(soc_diff_series) if soc_diff_series else float("nan")
    final_soc_diff_cyc = abs(cyc_soc_a[-1] - cyc_soc_b[-1])

    cycle_metrics.append(
        {
            "cycle": int(cyc),
            "start_voltage_a": float(cyc_va[0]),
            "end_voltage_a": float(cyc_va[-1]),
            "start_voltage_b": float(cyc_vb[0]),
            "end_voltage_b": float(cyc_vb[-1]),
            "start_soc_a": float(cyc_soc_a[0]),
            "end_soc_a": float(cyc_soc_a[-1]),
            "start_soc_b": float(cyc_soc_b[0]),
            "end_soc_b": float(cyc_soc_b[-1]),
            "reff_a": float(eff_ra),
            "reff_b": float(eff_rb),
            "max_soc_diff": float(max_soc_diff_cyc),
            "final_soc_diff": float(final_soc_diff_cyc),
            "avg_ia": float(avg_ia),
            "avg_ib": float(avg_ib),
        }
    )

# [DIAGNOSTIC] Cycle Data Collection Verification — placed here so cycle_metrics is already computed
with st.expander("🔍 Cycle Data Diagnostic (Debug)", expanded=False):
    st.markdown("**Verify event-level collection and full-cycle progress mapping.**")

    _diag_full_requested = int(stored_signature.get("full_cycle_count_requested", stored_signature.get("cycle_count", 1)))
    _diag_event_requested = int(stored_signature.get("event_count_requested", _diag_full_requested))
    _diag_event_executed = int(getattr(sim_result, "event_count_executed", sim_result.completed_cycles))
    _diag_full_completed = int(
        getattr(
            sim_result,
            "full_cycles_completed",
            (_diag_event_executed // 2) if bool(stored_signature.get("alternate_charge_discharge", False)) else _diag_event_executed,
        )
    )
    _diag_unique = set(int(c) for c in cycle_index_trace) if cycle_index_trace else set()

    diag_col1, diag_col2, diag_col3, diag_col4 = st.columns(4)
    diag_col1.metric("Requested Full Cycles", _diag_full_requested)
    diag_col2.metric("Requested Events", _diag_event_requested)
    diag_col3.metric("Executed Events", _diag_event_executed)
    diag_col4.metric("Completed Full Cycles", _diag_full_completed)

    if cycle_metrics:
        st.subheader("All Collected Cycle Records")
        _diag_rows = []
        for m in cycle_metrics:
            _diag_rows.append({
                "Cycle": int(m["cycle"]),
                "Start V_A [V]": f"{m.get('start_voltage_a', float('nan')):.6f}",
                "End V_A [V]": f"{m.get('end_voltage_a', float('nan')):.6f}",
                "Start SOC_A [%]": f"{m.get('start_soc_a', float('nan')):.2f}",
                "End SOC_A [%]": f"{m.get('end_soc_a', float('nan')):.2f}",
                "Start V_B [V]": f"{m.get('start_voltage_b', float('nan')):.6f}",
                "End V_B [V]": f"{m.get('end_voltage_b', float('nan')):.6f}",
                "Start SOC_B [%]": f"{m.get('start_soc_b', float('nan')):.2f}",
                "End SOC_B [%]": f"{m.get('end_soc_b', float('nan')):.2f}",
                "Reff_A [mΩ]": f"{m.get('reff_a', float('nan'))*1000:.3f}",
                "Reff_B [mΩ]": f"{m.get('reff_b', float('nan'))*1000:.3f}",
            })
        st.dataframe(_diag_rows, use_container_width=True, height=400)
        st.info(
            f"Total cycle records: {len(cycle_metrics)} | "
            f"First: Cycle {cycle_metrics[0]['cycle']} | Last: Cycle {cycle_metrics[-1]['cycle']}"
        )
        if _diag_event_requested > len(cycle_metrics):
            st.warning(
                f"⚠️ MISMATCH: Requested {_diag_event_requested} events but only {len(cycle_metrics)} records collected. "
                f"Missing {_diag_event_requested - len(cycle_metrics)} event records. "
                f"Likely cause: Max Cycle Time hit before all cycles completed."
            )
    else:
        st.warning(
            f"⚠️ No cycle metrics collected. "
            f"Trace has {len(_diag_unique)} unique cycle indices but cycle_metrics is empty. "
            f"Check that simulation_mode is Full Cycle Mode."
        )

if cycle_metrics:
    st.session_state["cycle_evolution_records"] = cycle_metrics

    st.markdown("---")
    st.subheader("Cycle Evolution Dashboard")
    st.caption("One summary record per completed event (half-cycle, event-level observability).")

    cyc_x = [m["cycle"] for m in cycle_metrics]
    a_eff_r = [m["reff_a"] for m in cycle_metrics]
    b_eff_r = [m["reff_b"] for m in cycle_metrics]
    a_end_v = [m["end_voltage_a"] for m in cycle_metrics]
    b_end_v = [m["end_voltage_b"] for m in cycle_metrics]
    max_soc_diff_c = [m["max_soc_diff"] for m in cycle_metrics]
    final_soc_diff_c = [m["final_soc_diff"] for m in cycle_metrics]
    a_avg_i_c = [m["avg_ia"] for m in cycle_metrics]
    b_avg_i_c = [m["avg_ib"] for m in cycle_metrics]

    fig_cycle, axc = plt.subplots(3, 2, figsize=(12, 10))

    axc[0, 0].plot(cyc_x, a_eff_r, color="tab:red", marker="o", label="Cell A")
    axc[0, 0].plot(cyc_x, b_eff_r, color="tab:blue", marker="o", label="Cell B")
    axc[0, 0].set_title("Effective Resistance vs Cycle")
    axc[0, 0].set_xlabel("Cycle")
    axc[0, 0].set_ylabel("Effective Resistance [Ohm]")
    axc[0, 0].grid(True, alpha=0.4)
    axc[0, 0].legend(fontsize=8)

    axc[0, 1].plot(cyc_x, a_end_v, color="tab:red", marker="o", label="Cell A")
    axc[0, 1].plot(cyc_x, b_end_v, color="tab:blue", marker="o", label="Cell B")
    axc[0, 1].set_title("End Voltage vs Cycle")
    axc[0, 1].set_xlabel("Cycle")
    axc[0, 1].set_ylabel("End Voltage [V]")
    axc[0, 1].grid(True, alpha=0.4)
    axc[0, 1].legend(fontsize=8)

    axc[1, 0].plot(cyc_x, max_soc_diff_c, color="tab:purple", marker="o")
    axc[1, 0].set_title("Max SOC Difference vs Cycle")
    axc[1, 0].set_xlabel("Cycle")
    axc[1, 0].set_ylabel("Max SOC Difference [%]")
    axc[1, 0].grid(True, alpha=0.4)

    axc[1, 1].plot(cyc_x, final_soc_diff_c, color="tab:orange", marker="o")
    axc[1, 1].set_title("Final SOC Difference vs Cycle")
    axc[1, 1].set_xlabel("Cycle")
    axc[1, 1].set_ylabel("Final SOC Difference [%]")
    axc[1, 1].grid(True, alpha=0.4)

    axc[2, 0].plot(cyc_x, a_avg_i_c, color="tab:red", marker="o", label="Cell A")
    axc[2, 0].plot(cyc_x, b_avg_i_c, color="tab:blue", marker="o", label="Cell B")
    axc[2, 0].set_title("Average Current vs Cycle")
    axc[2, 0].set_xlabel("Cycle")
    axc[2, 0].set_ylabel("Average Current [A]")
    axc[2, 0].grid(True, alpha=0.4)
    axc[2, 0].legend(fontsize=8)

    axc[2, 1].axis("off")

    plt.tight_layout()
    st.pyplot(fig_cycle)

    st.markdown("**Cycle Evolution Summary (Per Completed Event)**")
    cycle_summary_rows = []
    for m in cycle_metrics:
        cycle_summary_rows.append(
            {
                "Cycle Index": m["cycle"],
                "Reff A [Ohm]": f"{m['reff_a']:.6f}",
                "Reff B [Ohm]": f"{m['reff_b']:.6f}",
                "End Voltage A [V]": f"{m['end_voltage_a']:.6f}",
                "End Voltage B [V]": f"{m['end_voltage_b']:.6f}",
                "Max SOC Difference [%]": f"{m['max_soc_diff']:.6f}",
                "Final SOC Difference [%]": f"{m['final_soc_diff']:.6f}",
                "Average IA [A]": f"{m['avg_ia']:.6f}",
                "Average IB [A]": f"{m['avg_ib']:.6f}",
            }
        )
    st.table(cycle_summary_rows)

# Offset-only thermal loss metrics (designer trade-off): P_loss = I^2 * R_offset
p_loss_a_trace = [(ia * ia) * cellA_resistance for ia in ia_trace]
p_loss_b_trace = [(ib * ib) * cellB_resistance for ib in ib_trace]
p_loss_total_trace = [pa + pb for pa, pb in zip(p_loss_a_trace, p_loss_b_trace)]

p_inst_a = p_loss_a_trace[-1]
p_inst_b = p_loss_b_trace[-1]
p_inst_total = p_inst_a + p_inst_b

p_avg_a = sum(p_loss_a_trace) / len(p_loss_a_trace)
p_avg_b = sum(p_loss_b_trace) / len(p_loss_b_trace)
p_avg_total = sum(p_loss_total_trace) / len(p_loss_total_trace)

e_loss_a_j = sum(p * dt for p in p_loss_a_trace)
e_loss_b_j = sum(p * dt for p in p_loss_b_trace)
e_loss_total_j = e_loss_a_j + e_loss_b_j

e_loss_a_wh = e_loss_a_j / 3600.0
e_loss_b_wh = e_loss_b_j / 3600.0
e_loss_total_wh = e_loss_total_j / 3600.0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Cycle Time [s]", f"{total_cycle_time:.1f}")
col2.metric("Final SOC_A [%]", f"{soc_a_final:.1f}")
col3.metric("Final SOC_B [%]", f"{soc_b_final:.1f}")
col4.metric("Max SOC Difference [%]", f"{max_soc_difference:.2f}")

st.caption(f"Stop Condition: {stop_reason}")
st.caption(f"Simulation execution count: {simulation_run_counter}")
if sim_result.cycle_reasons:
    with st.expander("Event Loop Summary"):
        for reason in sim_result.cycle_reasons:
            st.write(reason)

st.markdown("---")
st.subheader("Resistance Offset Trade-off Metrics")

tcol1, tcol2, tcol3 = st.columns(3)
tcol1.metric("Instantaneous Offset Loss [W]", f"A: {p_inst_a:.4f} | B: {p_inst_b:.4f} | Total: {p_inst_total:.4f}")
tcol2.metric("Average Offset Loss [W]", f"A: {p_avg_a:.4f} | B: {p_avg_b:.4f} | Total: {p_avg_total:.4f}")
tcol3.metric("Total Offset Loss [Wh]", f"A: {e_loss_a_wh:.6f} | B: {e_loss_b_wh:.6f} | Total: {e_loss_total_wh:.6f}")

st.caption(
    f"Offset-loss energy (J): A={e_loss_a_j:.3f}, B={e_loss_b_j:.3f}, Total={e_loss_total_j:.3f}. "
    f"SOC divergence: Max={max_soc_difference:.3f}% | Final={final_soc_difference:.3f}%"
)

st.table([
    {
        "Cell": "A",
        "Offset [mOhm]": f"{cellA_resistance_mOhm:.1f}",
        "Instant P_loss [W]": f"{p_inst_a:.6f}",
        "Average P_loss [W]": f"{p_avg_a:.6f}",
        "Total E_loss [J]": f"{e_loss_a_j:.6f}",
        "Total E_loss [Wh]": f"{e_loss_a_wh:.8f}",
    },
    {
        "Cell": "B",
        "Offset [mOhm]": f"{cellB_resistance_mOhm:.1f}",
        "Instant P_loss [W]": f"{p_inst_b:.6f}",
        "Average P_loss [W]": f"{p_avg_b:.6f}",
        "Total E_loss [J]": f"{e_loss_b_j:.6f}",
        "Total E_loss [Wh]": f"{e_loss_b_wh:.8f}",
    },
    {
        "Cell": "Total",
        "Offset [mOhm]": "-",
        "Instant P_loss [W]": f"{p_inst_total:.6f}",
        "Average P_loss [W]": f"{p_avg_total:.6f}",
        "Total E_loss [J]": f"{e_loss_total_j:.6f}",
        "Total E_loss [Wh]": f"{e_loss_total_wh:.8f}",
    },
])

col5, col6 = st.columns(2)
col5.metric("Final Cell A Current [A]", f"{ia_final:.3f}")
col6.metric("Final Cell B Current [A]", f"{ib_final:.3f}")
st.caption(f"Final C-rate (A/B): {ca_rate:.2f}C / {cb_rate:.2f}C")
st.caption(f"Applied pack current: {pack_current:+.3f} A ({pack_current_mA:+d} mA), mode={current_mode}")
st.caption(f"Pack 1C reference: {pack_1c_current_a:.3f} A for nominal {pack_capacity_ah:.3f} Ah -> applied {pack_c_rate:+.3f} C")

st.markdown("---")
st.subheader("Cycle Window Summary")
wcol1, wcol2, wcol3 = st.columns(3)
wcol1.metric("Total Cycles Run", f"{total_cycles_run}")
wcol2.metric("Displayed Cycles", f"{displayed_cycle_start}~{displayed_cycle_end} ({displayed_cycle_count})")
wcol3.metric("Max SOC Difference in Window [%]", f"{window_max_soc_difference:.3f}")

wcol4, wcol5 = st.columns(2)
wcol4.metric("SOC_A Start/End [%]", f"{window_soc_a_start:.3f} -> {window_soc_a_end:.3f}")
wcol5.metric("SOC_B Start/End [%]", f"{window_soc_b_start:.3f} -> {window_soc_b_end:.3f}")

st.markdown("---")
st.subheader("C-rate Summary")
scol1, scol2, scol3, scol4 = st.columns(4)
scol1.metric("Peak Cell A C-rate", f"{peak_ca_rate:.3f}C")
scol2.metric("Peak Cell B C-rate", f"{peak_cb_rate:.3f}C")
scol3.metric("Average Cell A C-rate", f"{avg_ca_rate:.3f}C")
scol4.metric("Average Cell B C-rate", f"{avg_cb_rate:.3f}C")
st.caption(f"Cell A: {ca_rate:.2f}C ({ia_final:.2f}A) | Cell B: {cb_rate:.2f}C ({ib_final:.2f}A)")

st.caption(
    f"1C 기준: Cell A = {ia_1c:.3f} A ({cellA_profile_name}, {cellA_capacity_mah:.0f} mAh, +{cellA_resistance_mOhm} mOhm offset), "
    f"Cell B = {ib_1c:.3f} A ({cellB_profile_name}, {cellB_capacity_mah:.0f} mAh, +{cellB_resistance_mOhm} mOhm offset)."
)

st.caption(
    "Why current change may look small near 1C: This model is linear for current split "
    "(IA/Ipack = RB/(RA+RB), IB/Ipack = RA/(RA+RB)). Changing |Ipack| mainly scales time-to-end and I^2R loss, "
    "while split ratio is mostly set by resistance difference."
)

with st.expander("Loaded Cell Profile Data (SOC vs DCIR)"):
    if _dfn_mode:
        st.info(
            "DFN mode: LCO cell profiles are **not used** for simulation calculations. "
            "DFN (Chen2020 NCM) has its own electrochemical internal resistance built in. "
            "The table below is shown for reference only.",
            icon="ℹ️",
        )
    dcol1, dcol2 = st.columns(2)
    dcol1.markdown(f"**Cell A: {cellA_profile_name}**")
    dcol1.table(
        [{"SOC [%]": soc, "DCIR [mOhm]": dcir * 1000.0} for soc, dcir in cellA_dcir_table]
    )
    dcol2.markdown(f"**Cell B: {cellB_profile_name}**")
    dcol2.table(
        [{"SOC [%]": soc, "DCIR [mOhm]": dcir * 1000.0} for soc, dcir in cellB_dcir_table]
    )

fig, axes = plt.subplots(3, 1, figsize=(11, 9), sharex=True)
fig.suptitle("Parallel Pack: Current Sharing & SOC Divergence", fontsize=14)

# Dynamically scale y-axis around 1C and the actual C-rate trace for readability.
rate_sign = 1.0 if current_mode == "Discharge" else -1.0
rate_ref = 1.0 * rate_sign

ca_dev = max(abs(x - rate_ref) for x in disp_ca_trace)
ca_span = max(ca_dev * 1.25, 0.05)
ca_y_min = rate_ref - ca_span
ca_y_max = rate_ref + ca_span

cb_dev = max(abs(x - rate_ref) for x in disp_cb_trace)
cb_span = max(cb_dev * 1.25, 0.05)
cb_y_min = rate_ref - cb_span
cb_y_max = rate_ref + cb_span

disp_ca_final = float(disp_ca_trace[-1])
disp_cb_final = float(disp_cb_trace[-1])
disp_ia_final = float(disp_ia_trace[-1])
disp_ib_final = float(disp_ib_trace[-1])

axes[0].plot(
    disp_time_trace,
    disp_ca_trace,
    color="tab:red",
    linewidth=2,
    label=f"Cell A ({disp_ca_final:.2f}C, {disp_ia_final:.2f}A)",
)
axes[0].axhline(
    rate_ref,
    color="tab:red",
    linestyle="--",
    linewidth=1.2,
    alpha=0.65,
    label="1C",
)
axes[0].set_ylabel("Cell A C-rate")
axes[0].set_ylim(ca_y_min, ca_y_max)
axes[0].grid(True, alpha=0.4)
axes[0].legend(fontsize=8, loc="upper right")

axes[1].plot(
    disp_time_trace,
    disp_cb_trace,
    color="tab:blue",
    linewidth=2,
    label=f"Cell B ({disp_cb_final:.2f}C, {disp_ib_final:.2f}A)",
)
axes[1].axhline(
    rate_ref,
    color="tab:blue",
    linestyle="--",
    linewidth=1.2,
    alpha=0.65,
    label="1C",
)
axes[1].set_ylabel("Cell B C-rate")
axes[1].set_ylim(cb_y_min, cb_y_max)
axes[1].grid(True, alpha=0.4)
axes[1].legend(fontsize=8, loc="upper right")

axes[2].plot(disp_time_trace, disp_soc_a_trace, color="tab:red", linewidth=2, label="Cell A SOC")
axes[2].plot(disp_time_trace, disp_soc_b_trace, color="tab:blue", linewidth=2, label="Cell B SOC")
axes[2].set_ylabel("SOC [%]")
axes[2].set_xlabel("Time [s]")
axes[2].set_ylim(-5, 105)
axes[2].grid(True, alpha=0.4)
axes[2].legend(fontsize=8, loc="upper right")

st.markdown("---")
st.subheader("Voltage Validation Viewer")
st.caption(f"Selected Cycle Window: {displayed_cycle_start} ~ {displayed_cycle_end}")
st.caption(f"Displayed Cycles: {displayed_cycle_count}")

voltage_display_mode = st.radio(
    "Voltage Display Mode",
    ["Full History", "Selected Cycle Only", "Cycle Overlay"],
    horizontal=True,
)

selected_cycle_for_voltage = None
overlay_cycles = []
if voltage_display_mode == "Selected Cycle Only":
    selected_cycle_for_voltage = st.selectbox(
        "Selected Cycle",
        options=available_cycles_in_window,
        index=max(0, len(available_cycles_in_window) - 1),
    )
elif voltage_display_mode == "Cycle Overlay":
    overlay_options = [c for c in (1, 50, 100) if c in available_cycles_in_window]
    overlay_cycles = st.multiselect(
        "Overlay Cycles",
        options=overlay_options,
        default=overlay_options,
    )
    if not overlay_cycles:
        st.warning("Select at least one cycle in Cycle Overlay mode.")
        st.stop()

fig2, vaxes = plt.subplots(2, 2, figsize=(12, 8))
overlay_color_map = {1: "red", 50: "blue", 100: "green"}
fallback_colors = ["tab:orange", "tab:purple", "tab:brown", "tab:olive", "tab:pink", "tab:cyan"]
stats_rows = []

if voltage_display_mode == "Full History":
    vaxes[0, 0].plot(disp_time_trace, disp_va_trace, color="tab:red", linewidth=2, label="Window")
    vaxes[0, 1].plot(disp_time_trace, disp_vb_trace, color="tab:blue", linewidth=2, label="Window")
    vaxes[1, 0].plot(disp_soc_a_trace, disp_va_trace, color="tab:red", linewidth=1.5, label="Window")
    vaxes[1, 1].plot(disp_soc_b_trace, disp_vb_trace, color="tab:blue", linewidth=1.5, label="Window")

    stats_rows.append(
        {
            "Cycle": f"Window {displayed_cycle_start}~{displayed_cycle_end}",
            "Cell": "A",
            "Start Voltage [V]": f"{disp_va_trace[0]:.4f}",
            "End Voltage [V]": f"{disp_va_trace[-1]:.4f}",
            "Min Voltage [V]": f"{min(disp_va_trace):.4f}",
            "Max Voltage [V]": f"{max(disp_va_trace):.4f}",
        }
    )
    stats_rows.append(
        {
            "Cycle": f"Window {displayed_cycle_start}~{displayed_cycle_end}",
            "Cell": "B",
            "Start Voltage [V]": f"{disp_vb_trace[0]:.4f}",
            "End Voltage [V]": f"{disp_vb_trace[-1]:.4f}",
            "Min Voltage [V]": f"{min(disp_vb_trace):.4f}",
            "Max Voltage [V]": f"{max(disp_vb_trace):.4f}",
        }
    )

elif voltage_display_mode == "Selected Cycle Only":
    cycle_idxs = cycle_to_indices.get(int(selected_cycle_for_voltage), [])
    cycle_t = [time_trace[i] for i in cycle_idxs]
    cycle_soc_a = [soc_a_trace[i] for i in cycle_idxs]
    cycle_soc_b = [soc_b_trace[i] for i in cycle_idxs]
    cycle_va = [va_trace[i] for i in cycle_idxs]
    cycle_vb = [vb_trace[i] for i in cycle_idxs]

    vaxes[0, 0].plot(cycle_t, cycle_va, color="red", linewidth=2, label=f"Cycle {selected_cycle_for_voltage}")
    vaxes[0, 1].plot(cycle_t, cycle_vb, color="blue", linewidth=2, label=f"Cycle {selected_cycle_for_voltage}")
    vaxes[1, 0].plot(cycle_soc_a, cycle_va, color="red", linewidth=1.5, label=f"Cycle {selected_cycle_for_voltage}")
    vaxes[1, 1].plot(cycle_soc_b, cycle_vb, color="blue", linewidth=1.5, label=f"Cycle {selected_cycle_for_voltage}")

    stats_rows.append(
        {
            "Cycle": f"{selected_cycle_for_voltage}",
            "Cell": "A",
            "Start Voltage [V]": f"{cycle_va[0]:.4f}",
            "End Voltage [V]": f"{cycle_va[-1]:.4f}",
            "Min Voltage [V]": f"{min(cycle_va):.4f}",
            "Max Voltage [V]": f"{max(cycle_va):.4f}",
        }
    )
    stats_rows.append(
        {
            "Cycle": f"{selected_cycle_for_voltage}",
            "Cell": "B",
            "Start Voltage [V]": f"{cycle_vb[0]:.4f}",
            "End Voltage [V]": f"{cycle_vb[-1]:.4f}",
            "Min Voltage [V]": f"{min(cycle_vb):.4f}",
            "Max Voltage [V]": f"{max(cycle_vb):.4f}",
        }
    )

else:
    for i, cyc in enumerate(overlay_cycles):
        cycle_idxs = cycle_to_indices.get(int(cyc), [])
        if not cycle_idxs:
            continue
        cycle_t = [time_trace[j] for j in cycle_idxs]
        cycle_soc_a = [soc_a_trace[j] for j in cycle_idxs]
        cycle_soc_b = [soc_b_trace[j] for j in cycle_idxs]
        cycle_va = [va_trace[j] for j in cycle_idxs]
        cycle_vb = [vb_trace[j] for j in cycle_idxs]

        color = overlay_color_map.get(int(cyc), fallback_colors[i % len(fallback_colors)])
        label = f"Cycle {cyc}"

        vaxes[0, 0].plot(cycle_t, cycle_va, color=color, linewidth=2, label=label)
        vaxes[0, 1].plot(cycle_t, cycle_vb, color=color, linewidth=2, label=label)
        vaxes[1, 0].plot(cycle_soc_a, cycle_va, color=color, linewidth=1.5, label=label)
        vaxes[1, 1].plot(cycle_soc_b, cycle_vb, color=color, linewidth=1.5, label=label)

        stats_rows.append(
            {
                "Cycle": f"{cyc}",
                "Cell": "A",
                "Start Voltage [V]": f"{cycle_va[0]:.4f}",
                "End Voltage [V]": f"{cycle_va[-1]:.4f}",
                "Min Voltage [V]": f"{min(cycle_va):.4f}",
                "Max Voltage [V]": f"{max(cycle_va):.4f}",
            }
        )
        stats_rows.append(
            {
                "Cycle": f"{cyc}",
                "Cell": "B",
                "Start Voltage [V]": f"{cycle_vb[0]:.4f}",
                "End Voltage [V]": f"{cycle_vb[-1]:.4f}",
                "Min Voltage [V]": f"{min(cycle_vb):.4f}",
                "Max Voltage [V]": f"{max(cycle_vb):.4f}",
            }
        )

vaxes[0, 0].set_title("Cell A Voltage vs Time")
vaxes[0, 0].set_ylabel("Voltage [V]")
vaxes[0, 0].set_xlabel("Time [s]")
vaxes[0, 0].grid(True, alpha=0.4)
vaxes[0, 0].legend(fontsize=8, loc="best")

vaxes[0, 1].set_title("Cell B Voltage vs Time")
vaxes[0, 1].set_ylabel("Voltage [V]")
vaxes[0, 1].set_xlabel("Time [s]")
vaxes[0, 1].grid(True, alpha=0.4)
vaxes[0, 1].legend(fontsize=8, loc="best")

vaxes[1, 0].set_title("Cell A Voltage vs SOC")
vaxes[1, 0].set_ylabel("Voltage [V]")
vaxes[1, 0].set_xlabel("SOC [%]")
vaxes[1, 0].grid(True, alpha=0.4)
vaxes[1, 0].legend(fontsize=8, loc="best")

vaxes[1, 1].set_title("Cell B Voltage vs SOC")
vaxes[1, 1].set_ylabel("Voltage [V]")
vaxes[1, 1].set_xlabel("SOC [%]")
vaxes[1, 1].grid(True, alpha=0.4)
vaxes[1, 1].legend(fontsize=8, loc="best")

st.markdown("**Displayed Voltage Stats**")
st.table(stats_rows)

plt.tight_layout()
st.pyplot(fig)
st.pyplot(fig2)

if cell_model_backend == "PyBaMM DFN (Chen2020)":
    st.caption(
        "Validation question: If Voltage vs SOC shows curvature/hysteresis-like shape and deviates from a single linear fit, "
        "DFN state evolution is visible through voltage behavior; if nearly straight with low deviation, behavior is closer "
        "to a simple SOC-based approximation in the selected window."
    )

st.caption(
    "SOC Divergence: Different resistance causes unbalanced current sharing and SOC drift. "
    "Current sharing rule: IA = Ipack * (RB / (RA + RB)), IB = Ipack * (RA / (RA + RB))."
)
