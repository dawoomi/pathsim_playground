from pathsim.blocks import Block

from cell_model import CellModel


class ParallelPackBlock(Block):
    """
    S1 mixed-cell parallel pack with current sharing and SOC tracking.

    Inputs
    ------
    pack_current : float
        Total pack current [A].

    Outputs
    -------
    cellA_current : float
        Current through cell A [A].
    cellB_current : float
        Current through cell B [A].
    cellA_soc : float
        State of charge for cell A [%].
    cellB_soc : float
        State of charge for cell B [%].

    Current Sharing
    ---------------
    IA = Ipack * (RB / (RA + RB))
    IB = Ipack * (RA / (RA + RB))

    SOC Update
    ----------
    Delegated to each CellModel via update(current, dt).
    """

    input_port_labels = {"pack_current": 0}
    output_port_labels = {
        "cellA_current": 0,
        "cellB_current": 1,
        "cellA_soc": 2,
        "cellB_soc": 3,
    }

    def __init__(
        self,
        cell_a: CellModel,
        cell_b: CellModel,
        current_sharing_source: str = "Placeholder Resistance",
    ):
        super().__init__()

        self.cell_a = cell_a
        self.cell_b = cell_b
        self.current_sharing_source = str(current_sharing_source)
        self._last_t = None
        self._debug_printed = False

        self.outputs[0] = 0.0  # cellA_current
        self.outputs[1] = 0.0  # cellB_current
        self.outputs[2] = self.cell_a.get_soc()  # cellA_soc
        self.outputs[3] = self.cell_b.get_soc()  # cellB_soc

    def update(self, t: float) -> float:
        # Compute dt
        if self._last_t is None:
            dt = 0.0
        else:
            dt = float(t) - self._last_t
        self._last_t = float(t)

        i_pack = float(self.inputs[0])

        soc_a = self.cell_a.get_soc()
        soc_b = self.cell_b.get_soc()
        if (
            self.current_sharing_source == "DFN Effective Resistance"
            and hasattr(self.cell_a, "get_effective_resistance")
            and hasattr(self.cell_b, "get_effective_resistance")
        ):
            r_a = max(float(self.cell_a.get_effective_resistance(current=i_pack)), 1e-12)
            r_b = max(float(self.cell_b.get_effective_resistance(current=i_pack)), 1e-12)
        else:
            r_a = max(float(self.cell_a.get_resistance()), 1e-12)
            r_b = max(float(self.cell_b.get_resistance()), 1e-12)

        # DEBUG: Print on first update or when SOC is at boundaries
        if not self._debug_printed or (abs(soc_a - 100.0) < 0.1 and abs(soc_b - 100.0) < 0.1):
            print(f"\n[ParallelPackBlock.update] t={t:.2f}s, SOC_A={soc_a:.1f}%, SOC_B={soc_b:.1f}%")
            print(f"  Current-sharing source: {self.current_sharing_source}")
            print(f"  r_a_total = {r_a:.6f} Ohm (from cell_a.get_resistance())")
            print(f"  r_b_total = {r_b:.6f} Ohm (from cell_b.get_resistance())")
            print(f"  Current sharing: i_a = i_pack * ({r_b:.6f} / {r_a + r_b:.6f}), i_b = i_pack * ({r_a:.6f} / {r_a + r_b:.6f})")
            self._debug_printed = True

        r_sum = r_a + r_b

        i_a = i_pack * (r_b / r_sum)
        i_b = i_pack * (r_a / r_sum)

        self.cell_a.update(i_a, dt)
        self.cell_b.update(i_b, dt)

        self.outputs[0] = i_a
        self.outputs[1] = i_b
        self.outputs[2] = self.cell_a.get_soc()
        self.outputs[3] = self.cell_b.get_soc()

        return 0.0
