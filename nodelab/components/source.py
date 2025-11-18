from nodelab.core.component import Component

class DCVoltageSource(Component):
    """
    Ideally independent DC Voltage Source.
    """
    def __init__(self, voltage, nodes):
        # nodes[0] = positive, nodes[1] = negative
        self._value = voltage
        self._nodes = nodes

    @property
    def value(self):
        return self._value

    @property
    def nodes(self):
        return self._nodes

class DCCurrentSource(Component):
    """
    Ideal DC Current Source.
    """
    def __init__(self, current, nodes):
        # nodes[0] = current leaves this node
        # nodes[1] = current enters this node
        # Arrow points from nodes[0] -> nodes[1]
        self._value = current
        self._nodes = nodes

    @property
    def value(self):
        return self._value

    @property
    def nodes(self):
        return self._nodes