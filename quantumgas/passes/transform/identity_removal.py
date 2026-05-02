import numpy as np
from quantumgas.passes.base import TransformationPass
from quantumgas.ir.dag import DAGCircuit, GateNode

class IdentityRemoval(TransformationPass):
    name = "identity_removal"

    def run(self, dag: DAGCircuit, analysis: dict) -> tuple[DAGCircuit, bool]:
        changed = False
        nodes_to_remove = []
        
        for node in dag.topological_sort():
            if isinstance(node, GateNode):
                remove = False
                name = node.gate.name
                if name == "I":
                    remove = True
                elif name in {"Rz", "Rx", "Ry"} and np.isclose(node.gate.params[0], 0.0):
                    remove = True
                elif name == "U3" and all(np.isclose(p, 0.0) for p in node.gate.params):
                    remove = True
                    
                if remove:
                    nodes_to_remove.append(node)
                    
        for node in nodes_to_remove:
            dag.remove_node(node)
            changed = True
            
        return dag, changed
