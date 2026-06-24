"""Main Streamlit app for S1 parallel-pack current sharing visualization."""

from datetime import datetime

import streamlit as st
import matplotlib.pyplot as plt

from pathsim import Connection

from cell_profiles import CELL_PROFILES, get_profile_names
from cell_model import LookupCellModel
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from simulation_engine import run_simulation


st.set_page_config(page_title="Parallel Pack S1", layout="wide")
st.title("Mixed Cell Pack Design (Parallel) - S1")

st.sidebar.header("Simulation Parameters")
current_mode = st.sidebar.radio("Pack Current Direction", ["Discharge", "Charge"], horizontal=True)
pack_c_rate_magnitude = st.sidebar.slider("Pack Current Magnitude [C-rate]", 0.0, 3.0, 1.0, 0.01)
cellA_profile_name = st.sidebar.selectbox("Cell A Profile", get_profile_names(), index=0)
cellB_profile_name = st.sidebar.selectbox("Cell B Profile", get_profile_names(), index=1)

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
    soc_lower_bound = 0.0
    soc_upper_bound = 100.0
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
        st.sidebar.caption("Cycle order alternates each cycle. Start direction follows Pack Current Direction.")
    else:
        cycle_count = 1
        alternate_charge_discharge = False
    st.sidebar.caption(f"Cycle termination bounds: {soc_lower_bound:.0f}% ~ {soc_upper_bound:.0f}%")

# Display controls should not trigger simulation rerun; they only filter stored results.
prev_result = st.session_state.get("simulation_result")
if prev_result and getattr(prev_result, "cycle_index_trace", None):
    viewer_max_cycles = int(max(prev_result.cycle_index_trace))
else:
    viewer_max_cycles = max(1, cycle_count)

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

st.sidebar.markdown("**Simulation Execution**")
run_simulation_clicked = st.sidebar.button("Run Simulation", type="primary")

# Convert units for internal use
cellA_profile = CELL_PROFILES[cellA_profile_name]
cellB_profile = CELL_PROFILES[cellB_profile_name]

cellA_resistance = cellA_resistance_mOhm / 1000.0  # mOhm -> Ohm
cellB_resistance = cellB_resistance_mOhm / 1000.0  # mOhm -> Ohm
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

# Calculate initial DCIR at initial SOC for display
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
initial_total_a_mohm = cellA_preview_model.get_resistance() * 1000.0
initial_total_b_mohm = cellB_preview_model.get_resistance() * 1000.0
initial_dcir_a = initial_total_a_mohm - cellA_resistance_mOhm
initial_dcir_b = initial_total_b_mohm - cellB_resistance_mOhm
total_r_a = cellA_resistance_mOhm + initial_dcir_a
total_r_b = cellB_resistance_mOhm + initial_dcir_b

st.markdown("---")
st.subheader("Cell Resistance Breakdown")
rcol1, rcol2 = st.columns(2)

with rcol1:
    st.markdown(f"**Cell A ({cellA_profile_name})**")
    st.write(f"Profile DCIR @{initial_soc_a_pct:.0f}%: {initial_dcir_a:.1f} mΩ")
    st.write(f"Offset (slider): {cellA_resistance_mOhm:.1f} mΩ")
    st.write(f"**Total: {total_r_a:.1f} mΩ**")

with rcol2:
    st.markdown(f"**Cell B ({cellB_profile_name})**")
    st.write(f"Profile DCIR @{initial_soc_b_pct:.0f}%: {initial_dcir_b:.1f} mΩ")
    st.write(f"Offset (slider): {cellB_resistance_mOhm:.1f} mΩ")
    st.write(f"**Total: {total_r_b:.1f} mΩ**")

st.write("CurrentSource -> ParallelPackBlock")

current_source = CurrentSource(current=pack_current)
cellA_model = LookupCellModel(
    capacity_ah=cellA_capacity_ah,
    initial_soc_pct=initial_soc_a_pct,
    resistance_offset_ohm=cellA_resistance,
    soc_dcir_table=cellA_dcir_table,
)
cellB_model = LookupCellModel(
    capacity_ah=cellB_capacity_ah,
    initial_soc_pct=initial_soc_b_pct,
    resistance_offset_ohm=cellB_resistance,
    soc_dcir_table=cellB_dcir_table,
)
parallel_pack = ParallelPackBlock(
    cell_a=cellA_model,
    cell_b=cellB_model,
)

connections = [
    Connection(current_source[0], parallel_pack[0]),
]

blocks = [
    current_source,
    parallel_pack,
]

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
    "cycle_pattern": cycle_pattern,
    "current_mode": current_mode,
    "pack_c_rate_magnitude": pack_c_rate_magnitude,
    "pack_current": pack_current,
    "cycle_count": cycle_count,
    "alternate_charge_discharge": alternate_charge_discharge,
}

cached_signature = st.session_state.get("simulation_input_signature")
sim_result = st.session_state.get("simulation_result")
config_is_stale = sim_result is not None and cached_signature is not None and cached_signature != simulation_signature

if run_simulation_clicked:
    with st.spinner("Running simulation..."):
        print("=== SIMULATION START ===")
        print(f"Timestamp: {datetime.now().isoformat(timespec='seconds')}")
        print(f"Cycle Count: {cycle_count}")
        print(f"Display Mode: {display_mode}")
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
            )
        except ValueError as exc:
            st.error(str(exc))
            st.stop()

        st.session_state["simulation_result"] = sim_result
        st.session_state["simulation_input_signature"] = simulation_signature
        st.session_state["simulation_timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state["simulation_run_counter"] = int(st.session_state.get("simulation_run_counter", 0)) + 1
        config_is_stale = False

if sim_result is None:
    st.info("No simulation result yet. Configure inputs, then click Run Simulation.")
    st.stop()
    raise SystemExit(0)

time_trace = sim_result.time_trace
ia_trace = sim_result.ia_trace
ib_trace = sim_result.ib_trace
soc_a_trace = sim_result.soc_a_trace
soc_b_trace = sim_result.soc_b_trace
cycle_index_trace = sim_result.cycle_index_trace
stop_reason = sim_result.stop_reason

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
disp_soc_a_trace = [soc_a_trace[i] for i in filtered_idx]
disp_soc_b_trace = [soc_b_trace[i] for i in filtered_idx]
disp_cycle_trace = [cycle_index_trace[i] for i in filtered_idx]

stored_signature = st.session_state.get("simulation_input_signature", {})
simulation_run_counter = int(st.session_state.get("simulation_run_counter", 0))
simulation_timestamp = st.session_state.get("simulation_timestamp", "-")
cycles_simulated = int(stored_signature.get("cycle_count", 1))

if config_is_stale:
    st.warning("Simulation configuration has changed.\nPress Run Simulation to update results.")

st.markdown("---")
st.subheader("Simulation Metadata")
mcol1, mcol2, mcol3 = st.columns(3)
mcol1.metric("Simulation Run #", f"{simulation_run_counter}")
mcol2.metric("Generated", simulation_timestamp)
mcol3.metric("Cycles Simulated", f"{cycles_simulated}")
st.caption(
    f"Simulation Mode: {stored_signature.get('simulation_mode', simulation_mode)} | "
    f"Cell A Profile: {stored_signature.get('cellA_profile_name', cellA_profile_name)} | "
    f"Cell B Profile: {stored_signature.get('cellB_profile_name', cellB_profile_name)}"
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
    with st.expander("Cycle Loop Summary"):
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

plt.tight_layout()
st.pyplot(fig)

st.caption(
    "SOC Divergence: Different resistance causes unbalanced current sharing and SOC drift. "
    "Current sharing rule: IA = Ipack * (RB / (RA + RB)), IB = Ipack * (RA / (RA + RB))."
)
