from pathsim.blocks import Block


class CurrentSource(Block):
    output_port_labels = {"out": 0}

    def __init__(self, current=2.0):
        super().__init__()
        self.current = float(current)
        self.outputs[0] = self.current

    def update(self, t):
        self.outputs[0] = self.current
        return 0.0
