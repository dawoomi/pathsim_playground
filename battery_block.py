import pybamm
from pathsim.blocks import Block


class PyBammBattery(Block):
    input_port_labels = {"in": 0}
    output_port_labels = {"out": 0}

    def __init__(self, dt=0.1, max_time=100.0):
        super().__init__()

        self.dt_pathsim = dt
        self.max_time = max_time
        self.solution = None
        self.last_voltage = 0.0

        self.model = pybamm.equivalent_circuit.Thevenin()
        self.param = self.model.default_parameter_values

        self.outputs[0] = 0.0

    def update(self, t):
        try:
            t_query = min(max(float(t), 1e-6), self.max_time)
            current = float(self.inputs[0])

            self.param["Current function [A]"] = current
            sim = pybamm.Simulation(self.model, parameter_values=self.param)
            self.solution = sim.solve([0.0, t_query])

            voltage = float(self.solution["Battery voltage [V]"].entries[-1])
            self.last_voltage = voltage
        except Exception as e:
            print(f"Warning in update: {e}")
            voltage = self.last_voltage

        self.outputs[0] = voltage
        return 0.0
