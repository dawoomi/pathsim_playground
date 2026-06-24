"""Main Streamlit app for S1 parallel-pack current sharing visualization."""

import streamlit as st
import matplotlib.pyplot as plt

from pathsim import Simulation, Connection

from cell_profiles import CELL_PROFILES, get_profile_names
from cell_model import LookupCellModel
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock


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
    sim_duration = st.sidebar.slider("Sim Duration [s]", 10.0, 200.0, 120.0, 10.0)
    max_cycle_time = None
else:
    sim_duration = None
    max_cycle_time = st.sidebar.slider("Max Cycle Time [s]", 100.0, 200000.0, 20000.0, 100.0)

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

with st.spinner("Running simulation..."):
    dt = 1.0
    sim = Simulation(blocks, connections=connections, dt=dt)
    sim.reset(0.0)

    time_trace = []
    ia_trace = []
    ib_trace = []
    soc_a_trace = []
    soc_b_trace = []

    elapsed = 0.0
    stop_reason = ""

    if simulation_mode == "Fixed Time Mode":
        n_steps = int(sim_duration / dt)
        for _ in range(n_steps):
            sim.timestep(dt=dt, adaptive=False)
            elapsed += dt

            ia = float(parallel_pack.outputs[0])
            ib = float(parallel_pack.outputs[1])
            soc_a = float(parallel_pack.outputs[2])
            soc_b = float(parallel_pack.outputs[3])

            time_trace.append(elapsed)
            ia_trace.append(ia)
            ib_trace.append(ib)
            soc_a_trace.append(soc_a)
            soc_b_trace.append(soc_b)

        stop_reason = "Fixed duration reached"
    else:
        if abs(pack_current) < 1e-12:
            st.error("Full Cycle Mode requires non-zero pack current.")
            st.stop()

        is_discharge = pack_current > 0.0
        max_steps = int(max_cycle_time / dt)

        for _ in range(max_steps):
            sim.timestep(dt=dt, adaptive=False)
            elapsed += dt

            ia = float(parallel_pack.outputs[0])
            ib = float(parallel_pack.outputs[1])
            soc_a = float(parallel_pack.outputs[2])
            soc_b = float(parallel_pack.outputs[3])

            time_trace.append(elapsed)
            ia_trace.append(ia)
            ib_trace.append(ib)
            soc_a_trace.append(soc_a)
            soc_b_trace.append(soc_b)

            if is_discharge and (soc_a <= 0.0 or soc_b <= 0.0):
                stop_reason = "Discharge end: at least one cell reached 0% SOC"
                break
            if (not is_discharge) and (soc_a >= 100.0 and soc_b >= 100.0):
                stop_reason = "Charge end: both cells reached 100% SOC"
                break

        if not stop_reason:
            stop_reason = "Max cycle time reached"

if not time_trace:
    st.warning("No simulation data generated. Check simulation settings.")
    st.stop()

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
peak_ca_rate = max(abs(x) for x in ca_trace)
peak_cb_rate = max(abs(x) for x in cb_trace)
avg_ca_rate = sum(abs(x) for x in ca_trace) / len(ca_trace)
avg_cb_rate = sum(abs(x) for x in cb_trace) / len(cb_trace)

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

ca_dev = max(abs(x - rate_ref) for x in ca_trace)
ca_span = max(ca_dev * 1.25, 0.05)
ca_y_min = rate_ref - ca_span
ca_y_max = rate_ref + ca_span

cb_dev = max(abs(x - rate_ref) for x in cb_trace)
cb_span = max(cb_dev * 1.25, 0.05)
cb_y_min = rate_ref - cb_span
cb_y_max = rate_ref + cb_span

axes[0].plot(
    time_trace,
    ca_trace,
    color="tab:red",
    linewidth=2,
    label=f"Cell A ({ca_rate:.2f}C, {ia_final:.2f}A)",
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
    time_trace,
    cb_trace,
    color="tab:blue",
    linewidth=2,
    label=f"Cell B ({cb_rate:.2f}C, {ib_final:.2f}A)",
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

axes[2].plot(time_trace, soc_a_trace, color="tab:red", linewidth=2, label="Cell A SOC")
axes[2].plot(time_trace, soc_b_trace, color="tab:blue", linewidth=2, label="Cell B SOC")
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
