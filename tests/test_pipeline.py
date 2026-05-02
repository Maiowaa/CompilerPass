from quantumgas.ir.circuit import QuantumCircuit
from quantumgas.pass_manager.pipeline import get_pipeline

def test_pipeline_O0():
    qc = QuantumCircuit(1)
    qc.rz(0.0, 0).h(0)
    
    pm = get_pipeline("O0")
    res = pm.run(qc)
    
    assert res.optimized_gates == 1
    assert res.optimized_circuit.gates[0].name == "H"

def test_pipeline_O1():
    qc = QuantumCircuit(2)
    qc.h(0).h(0).rz(0.1, 1).rz(0.2, 1)
    
    pm = get_pipeline("O1")
    res = pm.run(qc)
    
    assert res.optimized_gates == 1
    assert res.optimized_circuit.gates[0].name == "Rz"
    assert round(res.optimized_circuit.gates[0].params[0], 2) == 0.3

def test_pipeline_O2():
    qc = QuantumCircuit(2)
    qc.cx(0, 1).z(0).cx(0, 1)
    
    pm = get_pipeline("O2")
    res = pm.run(qc)
    
    assert res.optimized_gates == 1
    assert res.optimized_circuit.gates[0].name == "Z"

def test_pipeline_O3():
    qc = QuantumCircuit(1)
    qc.h(0).rz(0.5, 0).h(0)
    
    pm = get_pipeline("O3")
    res = pm.run(qc)
    
    assert res.optimized_gates == 1
    assert res.optimized_circuit.gates[0].name == "Rx"
    assert res.optimized_circuit.gates[0].params[0] == 0.5
