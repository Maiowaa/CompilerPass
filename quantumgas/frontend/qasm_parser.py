import re
import math
from quantumgas.ir.circuit import QuantumCircuit

class QASMParser:
    def __init__(self):
        self.qubit_map = {}
        self.num_qubits = 0
        
    def parse(self, qasm_str: str) -> QuantumCircuit:
        self.qubit_map = {}
        self.num_qubits = 0
        
        lines = qasm_str.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('//'): continue
            
            if line.startswith('qreg '):
                match = re.match(r'qreg\s+([a-zA-Z0-9_]+)\[(\d+)\];', line)
                if match:
                    name = match.group(1)
                    size = int(match.group(2))
                    for i in range(size):
                        self.qubit_map[f"{name}[{i}]"] = self.num_qubits
                        self.num_qubits += 1
                        
        qc = QuantumCircuit(self.num_qubits)
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('//'): continue
            if line.startswith('OPENQASM') or line.startswith('include'): continue
            if line.startswith('qreg ') or line.startswith('creg '): continue
            
            match = re.match(r'([a-z0-9]+)(\([^)]+\))?\s+(.+);', line)
            if match:
                gate_name = match.group(1)
                params_str = match.group(2)
                args_str = match.group(3)
                
                params = []
                if params_str:
                    params_str = params_str[1:-1]
                    for p in params_str.split(','):
                        safe_dict = {"pi": math.pi, "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos}
                        p_stripped = p.strip()
                        # simple replace for basic math instead of eval if preferred, but eval is easier
                        try:
                            val = eval(p_stripped, {"__builtins__": None}, safe_dict)
                            params.append(float(val))
                        except Exception:
                            params.append(0.0)
                            
                args = [arg.strip() for arg in args_str.split(',')]
                q_indices = [self.qubit_map[arg] for arg in args if arg in self.qubit_map]
                
                if not q_indices: continue
                
                if gate_name == 'h': qc.h(q_indices[0])
                elif gate_name == 'x': qc.x(q_indices[0])
                elif gate_name == 'y': qc.y(q_indices[0])
                elif gate_name == 'z': qc.z(q_indices[0])
                elif gate_name == 's': qc.s(q_indices[0])
                elif gate_name == 'sdg': qc.sdg(q_indices[0])
                elif gate_name == 't': qc.t(q_indices[0])
                elif gate_name == 'tdg': qc.tdg(q_indices[0])
                elif gate_name == 'cx': qc.cx(q_indices[0], q_indices[1])
                elif gate_name == 'cz': qc.cz(q_indices[0], q_indices[1])
                elif gate_name == 'rz': qc.rz(params[0], q_indices[0])
                elif gate_name == 'rx': qc.rx(params[0], q_indices[0])
                elif gate_name == 'ry': qc.ry(params[0], q_indices[0])
                elif gate_name == 'u3': qc.u3(params[0], params[1], params[2], q_indices[0])
                
        return qc
        
    def parse_file(self, filename: str) -> QuantumCircuit:
        with open(filename, 'r') as f:
            return self.parse(f.read())
