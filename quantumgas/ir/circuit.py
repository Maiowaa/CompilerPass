from .gate import Gate

class QuantumCircuit:
    def __init__(self, num_qubits: int):
        self.num_qubits = num_qubits
        self.gates: list[Gate] = []

    def append(self, gate: Gate) -> None:
        """Append a gate to the circuit."""
        for q in gate.qubits:
            if q < 0 or q >= self.num_qubits:
                raise ValueError(f"Qubit {q} out of bounds for {self.num_qubits}-qubit circuit")
        self.gates.append(gate)
        
    def __len__(self) -> int:
        return len(self.gates)
        
    def __iter__(self):
        return iter(self.gates)

    # Convenience methods for adding common gates
    def h(self, qubit: int) -> "QuantumCircuit":
        self.append(Gate.H(qubit))
        return self

    def x(self, qubit: int) -> "QuantumCircuit":
        self.append(Gate.X(qubit))
        return self

    def y(self, qubit: int) -> "QuantumCircuit":
        self.append(Gate.Y(qubit))
        return self

    def z(self, qubit: int) -> "QuantumCircuit":
        self.append(Gate.Z(qubit))
        return self

    def s(self, qubit: int) -> "QuantumCircuit":
        self.append(Gate.S(qubit))
        return self

    def sdg(self, qubit: int) -> "QuantumCircuit":
        self.append(Gate.Sdg(qubit))
        return self

    def t(self, qubit: int) -> "QuantumCircuit":
        self.append(Gate.T(qubit))
        return self

    def tdg(self, qubit: int) -> "QuantumCircuit":
        self.append(Gate.Tdg(qubit))
        return self

    def cx(self, control: int, target: int) -> "QuantumCircuit":
        self.append(Gate.CX(control, target))
        return self

    def cz(self, control: int, target: int) -> "QuantumCircuit":
        self.append(Gate.CZ(control, target))
        return self

    def rz(self, theta: float, qubit: int) -> "QuantumCircuit":
        self.append(Gate.Rz(theta, qubit))
        return self

    def rx(self, theta: float, qubit: int) -> "QuantumCircuit":
        self.append(Gate.Rx(theta, qubit))
        return self

    def ry(self, theta: float, qubit: int) -> "QuantumCircuit":
        self.append(Gate.Ry(theta, qubit))
        return self

    def u3(self, theta: float, phi: float, lam: float, qubit: int) -> "QuantumCircuit":
        self.append(Gate.U3(theta, phi, lam, qubit))
        return self
