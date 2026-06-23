"""
run_sim.py  —  Chemical Fuse chain example
────────────────────────────────────────────────────────────────────────────
Signal chain:

  CurrentSource
      ↓  (current_in)
  ChemicalFuse  ←── HeaterTriggerBlock  (triggers at t=50 s)
      ↓  (current_out)
  PyBammBattery
      ↓
  (all signals captured in separate Scopes, plotted together)

Plots (3 subplots):
  1. fuse_state      (0=CLOSED, 1=HEATING, 2=OPEN)
  2. current_out     [A]
  3. battery voltage [V]
"""

import streamlit as st
import matplotlib.pyplot as plt

from pathsim import Simulation, Connection
from pathsim.blocks import Scope

from current_block import CurrentSource
from battery_block import PyBammBattery
from fuse_block import ChemicalFuse, HeaterTriggerBlock

# ── sidebar controls ────────────────────────────────────────────────────────
st.sidebar.header("Simulation Parameters")
current_val    = st.sidebar.slider("Current [A]",         0.0, 10.0, 3.0, 0.5)
heater_power   = st.sidebar.slider("Heater Power [W]",    1.0, 50.0, 10.0, 1.0)
blow_energy    = st.sidebar.slider("Blow Energy [J]",    10.0, 500.0, 100.0, 10.0)
trigger_time   = st.sidebar.slider("Heater Trigger [s]",  0.0,  90.0,  50.0,  5.0)
sim_duration   = st.sidebar.slider("Sim Duration [s]",   10.0, 200.0, 120.0, 10.0)

st.title("Chemical Fuse + PyBaMM Battery Simulation")

# ── build blocks ─────────────────────────────────────────────────────────────
current_source  = CurrentSource(current=current_val)
heater_trigger  = HeaterTriggerBlock(trigger_time=trigger_time)
fuse            = ChemicalFuse(heater_power=heater_power, blow_energy=blow_energy)
battery         = PyBammBattery(dt=0.1, max_time=sim_duration)

scope_fuse_state    = Scope()   # fuse.outputs[1]
scope_current_out   = Scope()   # fuse.outputs[0]
scope_voltage       = Scope()   # battery.outputs[0]

# ── wire connections ──────────────────────────────────────────────────────────
#   Connection(src_block, dst_block, src_port=0, dst_port=0)
connections = [
    Connection(current_source,  fuse,              0, 0),  # current → fuse.current_in
    Connection(heater_trigger,  fuse,              0, 1),  # heater  → fuse.heater_enable
    Connection(fuse,            battery,           0, 0),  # current_out → battery
    Connection(fuse,            scope_current_out, 0, 0),  # log current_out
    Connection(fuse,            scope_fuse_state,  1, 0),  # log fuse_state
    Connection(battery,         scope_voltage,     0, 0),  # log voltage
]

blocks = [
    current_source, heater_trigger, fuse,
    battery,
    scope_fuse_state, scope_current_out, scope_voltage,
]

# ── run ───────────────────────────────────────────────────────────────────────
with st.spinner("Running simulation…"):
    sim = Simulation(blocks, connections=connections, dt=1.0)
    sim.run(sim_duration)

# ── read results ──────────────────────────────────────────────────────────────
t_fs, data_fs   = scope_fuse_state.read()
t_co, data_co   = scope_current_out.read()
t_v,  data_v    = scope_voltage.read()

# ── plot ──────────────────────────────────────────────────────────────────────
STATE_LABELS = {0: "CLOSED", 1: "HEATING", 2: "OPEN"}

fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
fig.suptitle("Chemical Fuse + Battery Simulation", fontsize=13)

# subplot 1 : fuse_state
ax0 = axes[0]
ax0.step(t_fs, data_fs[0], where="post", color="purple", linewidth=2)
ax0.set_ylabel("Fuse State")
ax0.set_yticks([0, 1, 2])
ax0.set_yticklabels(["CLOSED", "HEATING", "OPEN"])
ax0.set_ylim(-0.3, 2.5)
ax0.axvline(trigger_time, color="gray", linestyle="--", linewidth=1, label=f"heater on @ {trigger_time}s")
ax0.legend(fontsize=8)
ax0.grid(True, alpha=0.4)

# subplot 2 : current_out
ax1 = axes[1]
ax1.plot(t_co, data_co[0], color="tab:blue", linewidth=2)
ax1.set_ylabel("Current Out [A]")
ax1.axvline(trigger_time, color="gray", linestyle="--", linewidth=1)
ax1.grid(True, alpha=0.4)

# subplot 3 : battery voltage
ax2 = axes[2]
ax2.plot(t_v, data_v[0], color="tab:red", linewidth=2)
ax2.set_ylabel("Voltage [V]")
ax2.set_xlabel("Time [s]")
ax2.axvline(trigger_time, color="gray", linestyle="--", linewidth=1)
ax2.grid(True, alpha=0.4)

plt.tight_layout()
st.pyplot(fig)

# ── summary table ─────────────────────────────────────────────────────────────
final_state = int(data_fs[0][-1]) if len(data_fs[0]) else 0
st.info(
    f"Final fuse state: **{STATE_LABELS.get(final_state, '?')}**  |  "
    f"Final current: **{float(data_co[0][-1]):.2f} A**  |  "
    f"Final voltage: **{float(data_v[0][-1]):.3f} V**"
)
