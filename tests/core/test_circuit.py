import pytest
from nodelab.core.circuit import Circuit
from nodelab.components.resistor import Resistor
from nodelab.components.source import DCVoltageSource, DCCurrentSource

def test_simple_voltage_source():
    # Circuit: 10V Source -> 2 Ohm Resistor -> Ground
    # Expected: 10V at Node 1, Current = 5A
    c = Circuit()
    c.add_component(DCVoltageSource(10, [1, 0]))
    c.add_component(Resistor(2, [1, 0]))
    
    res = c.solve()
    assert res[1] == 10.0

def test_simple_current_source():
    # Circuit: 2A Source pumping into Node 1 -> 5 Ohm Resistor -> Ground
    # Expected: V = I * R = 2 * 5 = 10V at Node 1
    c = Circuit()
    c.add_component(DCCurrentSource(2, [0, 1])) # 0->1 (Enters 1)
    c.add_component(Resistor(5, [1, 0]))
    
    res = c.solve()
    assert res[1] == 10.0

def test_superposition_mix():
    # Circuit: Voltage Source (5V) -- R1(10) -- Node 2 -- Current Source(1A) -- Ground
    #                                            |
    #                                          R2(10)
    #                                            |
    #                                          Ground
    # Node 1 (5V) connected to Node 2 via R1. Node 2 also has 1A entering and R2 to ground.
    # KCL at Node 2: (5 - V2)/10 + 1 = V2/10
    # 0.5 - 0.1*V2 + 1 = 0.1*V2
    # 1.5 = 0.2*V2  => V2 = 7.5V
    
    c = Circuit()
    c.add_component(DCVoltageSource(5, [1, 0]))
    c.add_component(Resistor(10, [1, 2]))
    c.add_component(Resistor(10, [2, 0]))
    c.add_component(DCCurrentSource(1, [0, 2])) # Pumps from GND to Node 2
    
    res = c.solve()
    assert res[1] == 5.0
    assert res[2] == 7.5