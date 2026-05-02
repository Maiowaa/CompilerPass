import numpy as np
from quantumgas.ir.circuit import QuantumCircuit
from quantumgas.ir.dag import DAGCircuit
from quantumgas.passes.transform.identity_removal import IdentityRemoval
from quantumgas.passes.transform.self_inverse_cancel import SelfInverseCancel
from quantumgas.passes.transform.inverse_cancel import InverseCancel
from quantumgas.passes.transform.rotation_merge import RotationMerge
from quantumgas.passes.transform.commutation_reorder import CommutationReorder
from quantumgas.passes.transform.peephole import Peephole
from quantumgas.passes.analysis.commutation_graph import CommutationGraph

def test_identity_removal():
    qc = QuantumCircuit(1)
    qc.rz(0.0, 0).rx(0.0, 0).h(0)
    dag = DAGCircuit.from_circuit(qc)
    
    pass_ = IdentityRemoval()
    dag, changed = pass_.run(dag, {})
    assert changed
    
    qc2 = dag.to_circuit()
    assert len(qc2) == 1
    assert qc2.gates[0].name == "H"

def test_self_inverse_cancel():
    qc = QuantumCircuit(2)
    qc.h(0).h(0).cx(0, 1).cx(0, 1).x(1)
    dag = DAGCircuit.from_circuit(qc)
    
    pass_ = SelfInverseCancel()
    dag, changed = pass_.run(dag, {})
    assert changed
    
    qc2 = dag.to_circuit()
    assert len(qc2) == 1
    assert qc2.gates[0].name == "X"

def test_inverse_cancel():
    qc = QuantumCircuit(1)
    qc.s(0).sdg(0).t(0)
    dag = DAGCircuit.from_circuit(qc)
    
    pass_ = InverseCancel()
    dag, changed = pass_.run(dag, {})
    assert changed
    
    qc2 = dag.to_circuit()
    assert len(qc2) == 1
    assert qc2.gates[0].name == "T"

def test_rotation_merge():
    qc = QuantumCircuit(1)
    qc.rz(np.pi/2, 0).rz(np.pi/2, 0).rx(0.1, 0).rx(0.2, 0)
    dag = DAGCircuit.from_circuit(qc)
    
    pass_ = RotationMerge()
    dag, changed = pass_.run(dag, {})
    assert changed
    
    qc2 = dag.to_circuit()
    assert len(qc2) == 2
    assert qc2.gates[0].name == "Rz"
    assert np.isclose(qc2.gates[0].params[0], np.pi)
    assert qc2.gates[1].name == "Rx"
    assert np.isclose(qc2.gates[1].params[0], 0.3)

def test_commutation_reorder():
    qc = QuantumCircuit(2)
    qc.cx(0, 1).z(0).cx(0, 1) # Z(0) commutes with CX(0,1), so CX(0,1) and CX(0,1) cancel
    dag = DAGCircuit.from_circuit(qc)
    
    cg = CommutationGraph().run(dag)
    pass_ = CommutationReorder()
    dag, changed = pass_.run(dag, {"commutation_graph": cg})
    assert changed
    
    qc2 = dag.to_circuit()
    assert len(qc2) == 1
    assert qc2.gates[0].name == "Z"

def test_peephole():
    qc = QuantumCircuit(1)
    qc.h(0).rz(0.5, 0).h(0).t(0).t(0)
    dag = DAGCircuit.from_circuit(qc)
    
    pass_ = Peephole()
    dag, changed = pass_.run(dag, {})
    assert changed
    
    qc2 = dag.to_circuit()
    assert len(qc2) == 2
    assert qc2.gates[0].name == "Rx"
    assert qc2.gates[0].params[0] == 0.5
    assert qc2.gates[1].name == "S"
