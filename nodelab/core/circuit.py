# nodelab/core/circuit.py

import numpy as np
from nodelab.components.resistor import Resistor
from nodelab.components.source import DCVoltageSource, DCCurrentSource # Import the new class

class Circuit:
    def __init__(self):
        self.components = []
        self.nodes_set = set()
        
    def add_component(self, component):
        self.components.append(component)
        for node in component.nodes:
            self.nodes_set.add(node)

    def solve(self):
        # 1. Map nodes to indices (excluding Ground '0')
        nodes_list = sorted(list(self.nodes_set))
        if 0 in nodes_list: nodes_list.remove(0)
        
        node_map = {node: i for i, node in enumerate(nodes_list)}
        num_nodes = len(nodes_list)
        
        # Only Voltage Sources increase the matrix size
        v_sources = [c for c in self.components if isinstance(c, DCVoltageSource)]
        num_vs = len(v_sources)
        
        dim = num_nodes + num_vs
        G_matrix = np.zeros((dim, dim))
        I_vector = np.zeros(dim) # This is the RHS vector

        # 2. Stamp Components
        for comp in self.components:
            n1, n2 = comp.nodes
            idx1 = node_map.get(n1, -1)
            idx2 = node_map.get(n2, -1)

            if isinstance(comp, Resistor):
                # Conductance (1/R) stamps
                g = 1.0 / comp.value
                if idx1 != -1:
                    G_matrix[idx1, idx1] += g
                    if idx2 != -1: G_matrix[idx1, idx2] -= g
                if idx2 != -1:
                    G_matrix[idx2, idx2] += g
                    if idx1 != -1: G_matrix[idx2, idx1] -= g

            elif isinstance(comp, DCVoltageSource):
                # Voltage Source stamps (row/col additions)
                vs_idx = num_nodes + v_sources.index(comp)
                I_vector[vs_idx] = comp.value # Set Voltage Value
                
                if idx1 != -1:
                    G_matrix[idx1, vs_idx] += 1
                    G_matrix[vs_idx, idx1] += 1
                if idx2 != -1:
                    G_matrix[idx2, vs_idx] -= 1
                    G_matrix[vs_idx, idx2] -= 1

            elif isinstance(comp, DCCurrentSource):
                # Current Source stamps (Directly into I_vector)
                # Current leaves n1 (negative effect on node equation)
                # Current enters n2 (positive effect on node equation)
                if idx1 != -1:
                    I_vector[idx1] -= comp.value 
                if idx2 != -1:
                    I_vector[idx2] += comp.value

        # 3. Solve Linear System
        try:
            solution = np.linalg.solve(G_matrix, I_vector)
        except np.linalg.LinAlgError:
            raise ValueError("Singular matrix. Circuit may be ill-conditioned (e.g., floating nodes).")
        
        # Map results
        results = {}
        for node, idx in node_map.items():
            results[node] = solution[idx]
        results[0] = 0.0
        
        return results