from quantumgas.passes.base import AnalysisPass
from quantumgas.ir.dag import DAGCircuit

class QubitLifetime(AnalysisPass):
    name = "qubit_lifetime"

    def run(self, dag: DAGCircuit) -> dict[int, tuple[int, int]]:
        lifetimes = {}
        sorted_nodes = dag.topological_sort()
        
        for q in range(dag.num_qubits):
            first = -1
            last = -1
            
            gate_index = 0
            for node in sorted_nodes:
                if hasattr(node, 'gate'):
                    if q in node.gate.qubits:
                        if first == -1:
                            first = gate_index
                        last = gate_index
                    gate_index += 1
            
            lifetimes[q] = (first, last)
            
        return lifetimes
