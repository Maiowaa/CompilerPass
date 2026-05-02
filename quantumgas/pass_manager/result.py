from dataclasses import dataclass, field
from quantumgas.ir.circuit import QuantumCircuit

@dataclass
class OptimizationResult:
    original_circuit: QuantumCircuit
    optimized_circuit: QuantumCircuit
    
    original_gates: int = 0
    optimized_gates: int = 0
    gate_reduction_pct: float = 0.0
    
    original_depth: int = 0
    optimized_depth: int = 0
    depth_reduction_pct: float = 0.0
    
    # List of (pass_name, gates_removed, time_ms)
    pass_log: list[tuple[str, int, float]] = field(default_factory=list)
