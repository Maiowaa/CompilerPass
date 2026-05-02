from quantumgas.passes.base import TransformationPass
from quantumgas.ir.dag import DAGCircuit, GateNode

class CommutationReorder(TransformationPass):
    name = "commutation_reorder"
    requires = ["commutation_graph"]

    def run(self, dag: DAGCircuit, analysis: dict) -> tuple[DAGCircuit, bool]:
        changed = False
        nodes_to_remove = set()
        cg = analysis["commutation_graph"]
        
        sorted_nodes = dag.topological_sort()
        
        # Precompute descendants and ancestors for efficiency
        descendants = {}
        def get_desc(node_id):
            if node_id in descendants: return descendants[node_id]
            desc = set()
            queue = [node_id]
            while queue:
                curr = queue.pop(0)
                for q_succs in dag.nodes[curr].successors.values():
                    for s in q_succs:
                        if s not in desc:
                            desc.add(s)
                            queue.append(s)
            descendants[node_id] = desc
            return desc
            
        ancestors = {}
        def get_anc(node_id):
            if node_id in ancestors: return ancestors[node_id]
            anc = set()
            queue = [node_id]
            while queue:
                curr = queue.pop(0)
                for q_preds in dag.nodes[curr].predecessors.values():
                    for p in q_preds:
                        if p not in anc:
                            anc.add(p)
                            queue.append(p)
            ancestors[node_id] = anc
            return anc

        for node in sorted_nodes:
            if not isinstance(node, GateNode): continue
            if node.node_id in nodes_to_remove: continue
            
            adj = node.gate.adjoint()
            desc = get_desc(node.node_id)
            
            # Find candidate inverses in descendants
            candidates = []
            for d_id in desc:
                if d_id in nodes_to_remove: continue
                d_node = dag.nodes[d_id]
                if isinstance(d_node, GateNode):
                    if d_node.gate.qubits == node.gate.qubits and \
                       d_node.gate.name == adj.name and \
                       d_node.gate.params == adj.params:
                        candidates.append(d_node)
                        
            # Try to cancel with the first valid candidate
            for cand in candidates:
                anc = get_anc(cand.node_id)
                between = desc.intersection(anc)
                
                can_cancel = True
                for b_id in between:
                    b_node = dag.nodes[b_id]
                    if isinstance(b_node, GateNode) and b_id not in nodes_to_remove:
                        if b_id not in cg.get(node.node_id, set()):
                            can_cancel = False
                            break
                            
                if can_cancel:
                    nodes_to_remove.add(node.node_id)
                    nodes_to_remove.add(cand.node_id)
                    changed = True
                    break
                    
        for node_id in nodes_to_remove:
            dag.remove_node(dag.nodes[node_id])
            
        return dag, changed
