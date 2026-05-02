from quantumgas.passes.base import AnalysisPass
from quantumgas.ir.dag import DAGCircuit, GateNode

class CommutationGraph(AnalysisPass):
    name = "commutation_graph"

    def run(self, dag: DAGCircuit) -> dict[int, set[int]]:
        commutes_with = {n.node_id: set() for n in dag.nodes.values() if isinstance(n, GateNode)}
        gate_nodes = [n for n in dag.nodes.values() if isinstance(n, GateNode)]
        
        for i in range(len(gate_nodes)):
            for j in range(i + 1, len(gate_nodes)):
                n1 = gate_nodes[i]
                n2 = gate_nodes[j]
                
                if self.commutes(n1, n2):
                    commutes_with[n1.node_id].add(n2.node_id)
                    commutes_with[n2.node_id].add(n1.node_id)
                    
        return commutes_with

    def commutes(self, n1: GateNode, n2: GateNode) -> bool:
        q1 = set(n1.gate.qubits)
        q2 = set(n2.gate.qubits)
        
        # Disjoint qubits always commute
        if not q1.intersection(q2):
            return True
            
        g1, g2 = n1.gate.name, n2.gate.name
        
        if g1 == "H" and g2 == "H": return True
        if g1 == "X" and g2 == "X": return True
        if g1 == "Y" and g2 == "Y": return True
        if g1 == "Z" and g2 == "Z": return True
        
        if g1 == "Rz" and g2 == "Rz": return True
        if g1 == "Rx" and g2 == "Rx": return True
        if g1 == "Ry" and g2 == "Ry": return True
        
        if (g1 == "Z" and g2 == "Rz") or (g1 == "Rz" and g2 == "Z"): return True
        if (g1 == "X" and g2 == "Rx") or (g1 == "Rx" and g2 == "X"): return True
        
        if g1 == "CX" and g2 == "CX":
            if n1.gate.qubits[0] == n2.gate.qubits[0]:
                return True
                
        if g1 == "CZ" and g2 == "CZ":
            return True
            
        if g1 == "Z" and g2 == "CX" and n1.gate.qubits[0] == n2.gate.qubits[0]: return True
        if g1 == "CX" and g2 == "Z" and n1.gate.qubits[0] == n2.gate.qubits[0]: return True
        
        if g1 == "X" and g2 == "CX" and n1.gate.qubits[0] == n2.gate.qubits[1]: return True
        if g1 == "CX" and g2 == "X" and n1.gate.qubits[1] == n2.gate.qubits[0]: return True
        
        return False
