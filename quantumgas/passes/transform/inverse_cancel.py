import numpy as np
from quantumgas.passes.base import TransformationPass
from quantumgas.ir.dag import DAGCircuit, GateNode

class InverseCancel(TransformationPass):
    name = "inverse_cancel"

    def run(self, dag: DAGCircuit, analysis: dict) -> tuple[DAGCircuit, bool]:
        changed = False
        nodes_to_remove = set()
        
        sorted_nodes = dag.topological_sort()
        
        for node in sorted_nodes:
            if not isinstance(node, GateNode): continue
            if node in nodes_to_remove: continue
            
            succ_sets = [dag.successors_on_qubit(node.node_id, q) for q in node.gate.qubits]
            common_succs = set.intersection(*succ_sets) if succ_sets else set()
            
            for succ_id in common_succs:
                succ_node = dag.nodes[succ_id]
                if isinstance(succ_node, GateNode) and succ_node not in nodes_to_remove:
                    if succ_node.gate.qubits == node.gate.qubits:
                        adj = node.gate.adjoint()
                        if succ_node.gate.name == adj.name and succ_node.gate.params == adj.params:
                            nodes_to_remove.add(node)
                            nodes_to_remove.add(succ_node)
                            changed = True
                            break
                        elif node.gate.matrix is not None and succ_node.gate.matrix is not None:
                            prod = succ_node.gate.matrix @ node.gate.matrix
                            identity = np.eye(prod.shape[0])
                            diag = np.diagonal(prod)
                            if np.allclose(np.abs(diag), 1.0):
                                phase = diag[0]
                                if np.allclose(prod, identity * phase):
                                    nodes_to_remove.add(node)
                                    nodes_to_remove.add(succ_node)
                                    changed = True
                                    break
                            
        for node in nodes_to_remove:
            dag.remove_node(node)
            
        return dag, changed
