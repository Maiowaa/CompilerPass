from quantumgas.ir.circuit import QuantumCircuit
from quantumgas.ir.dag import DAGCircuit
from quantumgas.passes.analysis.circuit_depth import CircuitDepth
from quantumgas.passes.analysis.qubit_lifetime import QubitLifetime
from quantumgas.passes.analysis.commutation_graph import CommutationGraph

def test_circuit_depth():
    qc = QuantumCircuit(2)
    qc.h(0).cx(0, 1).h(0)
    dag = DAGCircuit.from_circuit(qc)
    
    pass_depth = CircuitDepth()
    depth = pass_depth.run(dag)
    assert depth == 3
    
def test_qubit_lifetime():
    qc = QuantumCircuit(3)
    qc.h(0).cx(0, 1).cx(1, 2)
    dag = DAGCircuit.from_circuit(qc)
    
    pass_lifetime = QubitLifetime()
    lifetimes = pass_lifetime.run(dag)
    
    assert lifetimes[0] == (0, 1)  # H, then CX(0,1)
    assert lifetimes[1] == (1, 2)  # CX(0,1), then CX(1,2)
    assert lifetimes[2] == (2, 2)  # CX(1,2) only

def test_commutation_graph():
    qc = QuantumCircuit(2)
    qc.z(0).rz(0.5, 0).x(1).cx(0, 1).z(1)
    # Gates: Z(0), Rz(0), X(1), CX(0,1), Z(1)
    # Z(0) and Rz(0) commute.
    # X(1) and CX(0,1) commute (CX target is 1).
    # Z(1) does NOT commute with CX(0,1) (CX target is 1).
    
    dag = DAGCircuit.from_circuit(qc)
    pass_comm = CommutationGraph()
    cg = pass_comm.run(dag)
    
    nodes = list(n for n in dag.nodes.values() if hasattr(n, 'gate'))
    nodes.sort(key=lambda n: n.node_id) # they are inserted in this order
    id_z0 = nodes[0].node_id
    id_rz0 = nodes[1].node_id
    id_x1 = nodes[2].node_id
    id_cx = nodes[3].node_id
    id_z1 = nodes[4].node_id
    
    assert id_rz0 in cg[id_z0]
    assert id_x1 in cg[id_cx]
    assert id_cx in cg[id_x1]
    assert id_z1 not in cg[id_cx]
