import numpy as np
from quantumgas.passes.base import TransformationPass
from quantumgas.ir.dag import DAGCircuit, GateNode
from quantumgas.ir.gate import Gate

class RotationMerge(TransformationPass):
    name = "rotation_merge"

    def run(self, dag: DAGCircuit, analysis: dict) -> tuple[DAGCircuit, bool]:
        changed = False
        nodes_to_remove = set()
        
        sorted_nodes = dag.topological_sort()
        
        for node in sorted_nodes:
            if not isinstance(node, GateNode): continue
            if node in nodes_to_remove: continue
            
            if node.gate.name in {"Rz", "Rx", "Ry"}:
                succ_sets = [dag.successors_on_qubit(node.node_id, q) for q in node.gate.qubits]
                common_succs = set.intersection(*succ_sets) if succ_sets else set()
                
                for succ_id in common_succs:
                    succ_node = dag.nodes[succ_id]
                    if isinstance(succ_node, GateNode) and succ_node not in nodes_to_remove:
                        if succ_node.gate.name == node.gate.name and succ_node.gate.qubits == node.gate.qubits:
                            new_theta = node.gate.params[0] + succ_node.gate.params[0]
                            
                            # Modulo 4pi (or 2pi considering global phase)
                            # Actually, just wrapping to [-2pi, 2pi] is safer.
                            # But let's just check if it's close to 0 mod 2pi for simplicity.
                            if np.isclose(new_theta % (2 * np.pi), 0.0) or np.isclose(new_theta % (2 * np.pi), 2 * np.pi):
                                nodes_to_remove.add(node)
                                nodes_to_remove.add(succ_node)
                            else:
                                if node.gate.name == "Rz":
                                    new_gate = Gate.Rz(new_theta, node.gate.qubits[0])
                                elif node.gate.name == "Rx":
                                    new_gate = Gate.Rx(new_theta, node.gate.qubits[0])
                                else:
                                    new_gate = Gate.Ry(new_theta, node.gate.qubits[0])
                                
                                succ_node.gate = new_gate
                                nodes_to_remove.add(node)
                                
                            changed = True
                            break
                            
        for node in nodes_to_remove:
            dag.remove_node(node)
            
        return dag, changed
