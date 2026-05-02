import itertools
from typing import Iterator, Optional
from .gate import Gate
from .circuit import QuantumCircuit

class DAGNode:
    def __init__(self, node_id: int):
        self.node_id = node_id
        # qubit -> set of predecessor node_ids
        self.predecessors: dict[int, set[int]] = {}
        # qubit -> set of successor node_ids
        self.successors: dict[int, set[int]] = {}

class GateNode(DAGNode):
    def __init__(self, node_id: int, gate: Gate):
        super().__init__(node_id)
        self.gate = gate

    def __repr__(self):
        return f"GateNode({self.node_id}, {self.gate.name}{self.gate.qubits})"

class InputNode(DAGNode):
    def __init__(self, node_id: int, qubit: int):
        super().__init__(node_id)
        self.qubit = qubit

    def __repr__(self):
        return f"InputNode({self.node_id}, q{self.qubit})"

class OutputNode(DAGNode):
    def __init__(self, node_id: int, qubit: int):
        super().__init__(node_id)
        self.qubit = qubit

    def __repr__(self):
        return f"OutputNode({self.node_id}, q{self.qubit})"

class DAGCircuit:
    def __init__(self, num_qubits: int):
        self.num_qubits = num_qubits
        self.nodes: dict[int, DAGNode] = {}
        self._next_id = 0
        
        self.input_nodes: list[InputNode] = []
        self.output_nodes: list[OutputNode] = []
        
        for q in range(num_qubits):
            inp = InputNode(self._get_id(), q)
            out = OutputNode(self._get_id(), q)
            self.nodes[inp.node_id] = inp
            self.nodes[out.node_id] = out
            self.input_nodes.append(inp)
            self.output_nodes.append(out)
            
            inp.successors[q] = {out.node_id}
            out.predecessors[q] = {inp.node_id}

    def _get_id(self) -> int:
        idx = self._next_id
        self._next_id += 1
        return idx

    @classmethod
    def from_circuit(cls, circuit: QuantumCircuit) -> "DAGCircuit":
        dag = cls(circuit.num_qubits)
        for gate in circuit:
            dag.apply_gate(gate)
        return dag

    def to_circuit(self) -> QuantumCircuit:
        qc = QuantumCircuit(self.num_qubits)
        for node in self.topological_sort():
            if isinstance(node, GateNode):
                qc.append(node.gate)
        return qc

    def apply_gate(self, gate: Gate) -> GateNode:
        node = GateNode(self._get_id(), gate)
        self.nodes[node.node_id] = node
        
        for q in gate.qubits:
            node.predecessors[q] = set()
            node.successors[q] = set()
            
            out_node = self.output_nodes[q]
            prev_nodes_ids = list(out_node.predecessors[q])
            
            for prev_id in prev_nodes_ids:
                prev_node = self.nodes[prev_id]
                prev_node.successors[q].remove(out_node.node_id)
                out_node.predecessors[q].remove(prev_id)
                
                prev_node.successors[q].add(node.node_id)
                node.predecessors[q].add(prev_id)
            
            node.successors[q].add(out_node.node_id)
            out_node.predecessors[q].add(node.node_id)
            
        return node

    def topological_sort(self) -> list[DAGNode]:
        in_degree = {n_id: 0 for n_id in self.nodes}
        for n_id, node in self.nodes.items():
            for q_successors in node.successors.values():
                for succ_id in q_successors:
                    in_degree[succ_id] += 1
                    
        queue = [n.node_id for n in self.input_nodes]
        result = []
        
        while queue:
            curr_id = queue.pop(0)
            result.append(self.nodes[curr_id])
            
            for q_successors in self.nodes[curr_id].successors.values():
                for succ_id in q_successors:
                    in_degree[succ_id] -= 1
                    if in_degree[succ_id] == 0:
                        queue.append(succ_id)
                        
        return result

    def layers(self) -> list[list[GateNode]]:
        depth: dict[int, int] = {n.node_id: 0 for n in self.input_nodes}
        for node in self.topological_sort():
            if node.node_id not in depth:
                max_pred_depth = 0
                for q_preds in node.predecessors.values():
                    for pred_id in q_preds:
                        max_pred_depth = max(max_pred_depth, depth[pred_id])
                depth[node.node_id] = max_pred_depth + 1
                
        max_depth = max(depth.values()) if depth else -1
        layers: list[list[GateNode]] = [[] for _ in range(max_depth + 1)]
        for node_id, d in depth.items():
            node = self.nodes[node_id]
            if isinstance(node, GateNode):
                layers[d].append(node)
                
        return [layer for layer in layers if layer]

    def remove_node(self, node: GateNode):
        for q in node.gate.qubits:
            preds = node.predecessors[q]
            succs = node.successors[q]
            
            for pred_id in preds:
                pred_node = self.nodes[pred_id]
                pred_node.successors[q].remove(node.node_id)
                for succ_id in succs:
                    pred_node.successors[q].add(succ_id)
                    
            for succ_id in succs:
                succ_node = self.nodes[succ_id]
                succ_node.predecessors[q].remove(node.node_id)
                for pred_id in preds:
                    succ_node.predecessors[q].add(pred_id)
                    
        del self.nodes[node.node_id]

    def successors_on_qubit(self, node_id: int, qubit: int) -> set[int]:
        return self.nodes[node_id].successors.get(qubit, set())

    def predecessors_on_qubit(self, node_id: int, qubit: int) -> set[int]:
        return self.nodes[node_id].predecessors.get(qubit, set())

    def insert_node_after(self, new_node: GateNode, target_node_id: int):
        # Insert a new node after a target node on specific qubits.
        # This will be useful for some passes later.
        pass
