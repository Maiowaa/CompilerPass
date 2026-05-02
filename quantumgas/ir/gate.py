from dataclasses import dataclass, field
import numpy as np
from typing import Optional

@dataclass(frozen=True)
class Gate:
    name: str
    qubits: tuple[int, ...]
    params: tuple[float, ...] = field(default_factory=tuple)
    matrix: Optional[np.ndarray] = field(default=None, repr=False, hash=False)

    def is_self_inverse(self) -> bool:
        if self.name in {"H", "X", "Y", "Z", "CX", "CZ"}:
            return True
        if self.matrix is not None:
            identity = np.eye(self.matrix.shape[0])
            return np.allclose(self.matrix @ self.matrix, identity)
        return False

    def adjoint(self) -> "Gate":
        if self.is_self_inverse():
            return self
        
        if self.name in {"Rz", "Rx", "Ry"}:
            adj_matrix = self.matrix.conj().T if self.matrix is not None else None
            return Gate(self.name, self.qubits, (-self.params[0],), adj_matrix)
        elif self.name == "S":
            return Gate.Sdg(self.qubits[0])
        elif self.name == "Sdg":
            return Gate.S(self.qubits[0])
        elif self.name == "T":
            return Gate.Tdg(self.qubits[0])
        elif self.name == "Tdg":
            return Gate.T(self.qubits[0])
        
        adj_name = f"{self.name}dg" if not self.name.endswith("dg") else self.name[:-2]
        adj_matrix = self.matrix.conj().T if self.matrix is not None else None
        return Gate(adj_name, self.qubits, self.params, adj_matrix)
        
    @classmethod
    def H(cls, qubit: int) -> "Gate":
        mat = (1 / np.sqrt(2)) * np.array([[1, 1], [1, -1]], dtype=complex)
        return cls("H", (qubit,), (), mat)

    @classmethod
    def X(cls, qubit: int) -> "Gate":
        mat = np.array([[0, 1], [1, 0]], dtype=complex)
        return cls("X", (qubit,), (), mat)

    @classmethod
    def Y(cls, qubit: int) -> "Gate":
        mat = np.array([[0, -1j], [1j, 0]], dtype=complex)
        return cls("Y", (qubit,), (), mat)

    @classmethod
    def Z(cls, qubit: int) -> "Gate":
        mat = np.array([[1, 0], [0, -1]], dtype=complex)
        return cls("Z", (qubit,), (), mat)
        
    @classmethod
    def S(cls, qubit: int) -> "Gate":
        mat = np.array([[1, 0], [0, 1j]], dtype=complex)
        return cls("S", (qubit,), (), mat)

    @classmethod
    def Sdg(cls, qubit: int) -> "Gate":
        mat = np.array([[1, 0], [0, -1j]], dtype=complex)
        return cls("Sdg", (qubit,), (), mat)

    @classmethod
    def T(cls, qubit: int) -> "Gate":
        mat = np.array([[1, 0], [0, np.exp(1j * np.pi / 4)]], dtype=complex)
        return cls("T", (qubit,), (), mat)

    @classmethod
    def Tdg(cls, qubit: int) -> "Gate":
        mat = np.array([[1, 0], [0, np.exp(-1j * np.pi / 4)]], dtype=complex)
        return cls("Tdg", (qubit,), (), mat)

    @classmethod
    def CX(cls, control: int, target: int) -> "Gate":
        mat = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0],
            [0, 0, 0, 1],
            [0, 0, 1, 0]
        ], dtype=complex)
        return cls("CX", (control, target), (), mat)

    @classmethod
    def CZ(cls, control: int, target: int) -> "Gate":
        mat = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0],
            [0, 0, 1, 0],
            [0, 0, 0, -1]
        ], dtype=complex)
        return cls("CZ", (control, target), (), mat)

    @classmethod
    def Rz(cls, theta: float, qubit: int) -> "Gate":
        mat = np.array([
            [np.exp(-1j * theta / 2), 0],
            [0, np.exp(1j * theta / 2)]
        ], dtype=complex)
        return cls("Rz", (qubit,), (theta,), mat)

    @classmethod
    def Rx(cls, theta: float, qubit: int) -> "Gate":
        cos = np.cos(theta / 2)
        isin = -1j * np.sin(theta / 2)
        mat = np.array([
            [cos, isin],
            [isin, cos]
        ], dtype=complex)
        return cls("Rx", (qubit,), (theta,), mat)

    @classmethod
    def Ry(cls, theta: float, qubit: int) -> "Gate":
        cos = np.cos(theta / 2)
        sin = np.sin(theta / 2)
        mat = np.array([
            [cos, -sin],
            [sin, cos]
        ], dtype=complex)
        return cls("Ry", (qubit,), (theta,), mat)

    @classmethod
    def U3(cls, theta: float, phi: float, lam: float, qubit: int) -> "Gate":
        cos = np.cos(theta / 2)
        sin = np.sin(theta / 2)
        mat = np.array([
            [cos, -np.exp(1j * lam) * sin],
            [np.exp(1j * phi) * sin, np.exp(1j * (phi + lam)) * cos]
        ], dtype=complex)
        return cls("U3", (qubit,), (theta, phi, lam), mat)
