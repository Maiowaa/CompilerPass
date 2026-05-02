from quantumgas.passes.base import TransformationPass
from quantumgas.ir.dag import DAGCircuit, GateNode

class SelfInverseCancel(TransformationPass):
    name = "self_inverse_cancel"

    def run(self, dag: DAGCircuit, analysis: dict) -> tuple[DAGCircuit, bool]:
        changed = False
        nodes_to_remove = set()
        
        sorted_nodes = dag.topological_sort()
        
        for node in sorted_nodes:
            if not isinstance(node, GateNode): continue
            if node in nodes_to_remove: continue
            
            if node.gate.is_self_inverse():
                succ_sets = [dag.successors_on_qubit(node.node_id, q) for q in node.gate.qubits]
                common_succs = set.intersection(*succ_sets) if succ_sets else set()
                
                for succ_id in common_succs:
                    succ_node = dag.nodes[succ_id]
                    if isinstance(succ_node, GateNode) and succ_node not in nodes_to_remove:
                        if succ_node.gate.name == node.gate.name and succ_node.gate.qubits == node.gate.qubits:
                            nodes_to_remove.add(node)
                            nodes_to_remove.add(succ_node)
                            changed = True
                            break
                            
        for node in nodes_to_remove:
            dag.remove_node(node)
            
        return dag, changed
