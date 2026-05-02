from quantumgas.passes.base import TransformationPass
from quantumgas.ir.dag import DAGCircuit, GateNode
from quantumgas.ir.gate import Gate

class Peephole(TransformationPass):
    name = "peephole"

    def run(self, dag: DAGCircuit, analysis: dict) -> tuple[DAGCircuit, bool]:
        changed = False
        nodes_to_remove = set()
        
        sorted_nodes = dag.topological_sort()
        
        for node in sorted_nodes:
            if not isinstance(node, GateNode): continue
            if node.node_id in nodes_to_remove: continue
            
            # Match T · T -> S
            if node.gate.name == "T":
                succs = dag.successors_on_qubit(node.node_id, node.gate.qubits[0])
                if len(succs) == 1:
                    succ_id = list(succs)[0]
                    succ_node = dag.nodes[succ_id]
                    if isinstance(succ_node, GateNode) and succ_node.gate.name == "T" and succ_id not in nodes_to_remove:
                        succ_node.gate = Gate.S(node.gate.qubits[0])
                        nodes_to_remove.add(node.node_id)
                        changed = True
                        continue

            # Match S · S -> Z
            if node.gate.name == "S":
                succs = dag.successors_on_qubit(node.node_id, node.gate.qubits[0])
                if len(succs) == 1:
                    succ_id = list(succs)[0]
                    succ_node = dag.nodes[succ_id]
                    if isinstance(succ_node, GateNode) and succ_node.gate.name == "S" and succ_id not in nodes_to_remove:
                        succ_node.gate = Gate.Z(node.gate.qubits[0])
                        nodes_to_remove.add(node.node_id)
                        changed = True
                        continue

            # Match H · G · H -> G'
            if node.gate.name == "H":
                succs = dag.successors_on_qubit(node.node_id, node.gate.qubits[0])
                if len(succs) == 1:
                    mid_id = list(succs)[0]
                    mid_node = dag.nodes[mid_id]
                    if isinstance(mid_node, GateNode) and mid_id not in nodes_to_remove:
                        if len(mid_node.gate.qubits) == 1:
                            mid_succs = dag.successors_on_qubit(mid_id, node.gate.qubits[0])
                            if len(mid_succs) == 1:
                                last_id = list(mid_succs)[0]
                                last_node = dag.nodes[last_id]
                                if isinstance(last_node, GateNode) and last_node.gate.name == "H" and last_id not in nodes_to_remove:
                                    
                                    new_gate = None
                                    if mid_node.gate.name == "Rz":
                                        new_gate = Gate.Rx(mid_node.gate.params[0], node.gate.qubits[0])
                                    elif mid_node.gate.name == "Rx":
                                        new_gate = Gate.Rz(mid_node.gate.params[0], node.gate.qubits[0])
                                    elif mid_node.gate.name == "X":
                                        new_gate = Gate.Z(node.gate.qubits[0])
                                    elif mid_node.gate.name == "Z":
                                        new_gate = Gate.X(node.gate.qubits[0])
                                        
                                    if new_gate is not None:
                                        mid_node.gate = new_gate
                                        nodes_to_remove.add(node.node_id)
                                        nodes_to_remove.add(last_id)
                                        changed = True
                                        continue
                                        
        for node_id in nodes_to_remove:
            dag.remove_node(dag.nodes[node_id])
            
        return dag, changed
