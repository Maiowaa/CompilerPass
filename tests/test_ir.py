import numpy as np
from quantumgas.ir.gate import Gate
from quantumgas.ir.circuit import QuantumCircuit
from quantumgas.ir.dag import DAGCircuit

def test_gate_primitives():
    h = Gate.H(0)
    assert h.name == "H"
    assert h.qubits == (0,)
    assert h.is_self_inverse()
    
    rx = Gate.Rx(np.pi / 2, 1)
    assert rx.name == "Rx"
    assert rx.params == (np.pi / 2,)
    assert not rx.is_self_inverse()
    
    # Test adjoint
    h_adj = h.adjoint()
    assert h_adj.name == "H"  # Self-inverse
    
    rx_adj = rx.adjoint()
    assert rx_adj.name == "Rx"
    assert rx_adj.params == (-np.pi / 2,)

def test_quantum_circuit():
    qc = QuantumCircuit(2)
    qc.h(0).cx(0, 1).x(1)
    
    assert len(qc) == 3
    assert qc.gates[0].name == "H"
    assert qc.gates[1].name == "CX"
    assert qc.gates[1].qubits == (0, 1)
    
def test_dag_circuit():
    qc = QuantumCircuit(2)
    qc.h(0).cx(0, 1).h(0)
    
    dag = DAGCircuit.from_circuit(qc)
    
    # Check number of nodes
    assert len(dag.nodes) == 4 + 3  # 4 IO nodes + 3 gates
    
    # Topological sort should return all gates
    sorted_nodes = dag.topological_sort()
    
    gate_nodes = [n for n in sorted_nodes if hasattr(n, 'gate')]
    assert len(gate_nodes) == 3
    assert gate_nodes[0].gate.name == "H"
    assert gate_nodes[1].gate.name == "CX"
    assert gate_nodes[2].gate.name == "H"
    
    # Round trip
    qc2 = dag.to_circuit()
    assert len(qc2) == 3
    assert qc2.gates[0].name == "H"
    assert qc2.gates[1].name == "CX"
    assert qc2.gates[2].name == "H"
