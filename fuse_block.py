"""
fuse_block.py
─────────────────────────────────────────────────────────────────────────────
ChemicalFuse  : Simplified S1 model of a 3-terminal chemical fuse used in
                multi-cell battery packs.

States
------
  CLOSED  (0) : current passes through unchanged
  HEATING (1) : heater is active; internal energy accumulates
  OPEN    (2) : blow energy threshold reached; current = 0, irreversible

Port map
--------
  inputs[0]  = current_in      (float, A)
  inputs[1]  = heater_enable   (bool / 0 or 1)
  outputs[0] = current_out     (float, A)
  outputs[1] = fuse_state      (int   0=CLOSED 1=HEATING 2=OPEN)

HeaterTriggerBlock
──────────────────
  Simple time-triggered block: outputs True when t >= trigger_time.
  outputs[0] = heater_enable   (bool)
"""

from pathsim.blocks import Block

# ── state constants ─────────────────────────────────────────────────────────
CLOSED  = 0
HEATING = 1
OPEN    = 2


class ChemicalFuse(Block):
    """
    S1 chemical-fuse model.

    Parameters
    ----------
    heater_power : float
        Power delivered by the heater element [W].
    blow_energy  : float
        Total energy required to blow the fuse [J].
    """

    input_port_labels  = {"current_in": 0, "heater_enable": 1}
    output_port_labels = {"current_out": 0, "fuse_state": 1}

    def __init__(self, heater_power: float = 10.0, blow_energy: float = 100.0):
        super().__init__()

        self.heater_power   = float(heater_power)
        self.blow_energy    = float(blow_energy)

        # internal state  (NOTE: Block base class owns `.state`, so we use
        #                  `._fuse_state` to avoid attribute collision)
        self.stored_energy = 0.0
        self._fuse_state   = CLOSED
        self._last_t       = None

        # initial outputs
        self.outputs[0] = 0.0          # current_out
        self.outputs[1] = float(CLOSED)  # fuse_state

    @property
    def fuse_state(self) -> int:
        """Read-only convenience accessor for the internal fuse state."""
        return self._fuse_state

    def update(self, t: float) -> float:
        # ── compute dt from elapsed time ─────────────────────────────────
        if self._last_t is None:
            dt = 0.0
        else:
            dt = float(t) - self._last_t
        self._last_t = float(t)

        current_in     = float(self.inputs[0])
        heater_enable  = bool(self.inputs[1])

        # ── state machine ────────────────────────────────────────────────
        if self._fuse_state == OPEN:
            # irreversible: stay OPEN regardless of inputs
            self.outputs[0] = 0.0
            self.outputs[1] = float(OPEN)

        elif self._fuse_state == HEATING:
            # accumulate heater energy
            self.stored_energy += self.heater_power * dt

            if self.stored_energy >= self.blow_energy:
                # blow condition met → transition to OPEN
                self._fuse_state = OPEN
                self.outputs[0]  = 0.0
            else:
                # still heating; current passes through
                self.outputs[0] = current_in

            self.outputs[1] = float(self._fuse_state)

        else:  # CLOSED
            if heater_enable:
                # heater activated → start accumulating
                self._fuse_state    = HEATING
                self.stored_energy += self.heater_power * dt
                # check if single-step blow (large dt edge case)
                if self.stored_energy >= self.blow_energy:
                    self._fuse_state = OPEN
                    self.outputs[0]  = 0.0
                else:
                    self.outputs[0] = current_in
            else:
                self.outputs[0] = current_in

            self.outputs[1] = float(self._fuse_state)

        return 0.0


class HeaterTriggerBlock(Block):
    """
    Outputs heater_enable = True when simulation time >= trigger_time.

    Parameters
    ----------
    trigger_time : float
        Time [s] at which the heater is switched on.
    """

    output_port_labels = {"heater_enable": 0}

    def __init__(self, trigger_time: float = 50.0):
        super().__init__()
        self.trigger_time = float(trigger_time)
        self.outputs[0]   = False

    def update(self, t: float) -> float:
        self.outputs[0] = float(t) >= self.trigger_time
        return 0.0


class CurrentThresholdTriggerBlock(Block):
    """
    Outputs heater_enable = True when the input current reaches a threshold.

    This is useful for manual fuse-test setups where you want the heater
    to turn on based on current instead of simulation time.

    Inputs
    ------
    current_in : float
        Measured current [A].

    Output
    ------
    heater_enable : bool
        True when current_in >= current_threshold.
    """

    input_port_labels = {"current_in": 0}
    output_port_labels = {"heater_enable": 0}

    def __init__(self, current_threshold: float = 3.0):
        super().__init__()
        self.current_threshold = float(current_threshold)
        self.outputs[0] = False

    def update(self, t: float) -> float:
        self.outputs[0] = float(self.inputs[0]) >= self.current_threshold
        return 0.0
