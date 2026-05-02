from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from quantumgas.pass_manager.result import OptimizationResult
from quantumgas.ir.circuit import QuantumCircuit

def render_circuit(circuit: QuantumCircuit, title: str = "Circuit") -> Panel:
    lines = [f"q_{i}: " for i in range(circuit.num_qubits)]
    
    for gate in circuit.gates:
        gate_str = gate.name
        if gate.params:
            params = [f"{p:.2f}" for p in gate.params]
            gate_str += f"({','.join(params)})"
            
        max_len = max(len(lines[i]) for i in range(circuit.num_qubits))
        for i in range(circuit.num_qubits):
            lines[i] = lines[i].ljust(max_len, '-')
            
        if len(gate.qubits) == 1:
            q = gate.qubits[0]
            lines[q] += f"-[{gate_str}]-"
        elif len(gate.qubits) == 2:
            q1, q2 = gate.qubits
            min_q, max_q = min(q1, q2), max(q1, q2)
            
            # Simple spacing for multi-qubit gates
            gate_len = len(gate_str) + 4
            for i in range(min_q, max_q + 1):
                if i == q1:
                    lines[i] += f"-{gate_str}-".center(gate_len, '-') if gate.name in ["CX", "CZ"] else f"-[{gate_str}]-".center(gate_len, '-')
                elif i == q2:
                    lines[i] += "-X-".center(gate_len, '-') if gate.name == "CX" else "-Z-".center(gate_len, '-')
                else:
                    lines[i] += "-|-".center(gate_len, '-')
                    
    max_len = max(len(lines[i]) for i in range(circuit.num_qubits))
    for i in range(circuit.num_qubits):
        lines[i] = lines[i].ljust(max_len, '-') + "-"
        
    return Panel("\n".join(lines), title=title, border_style="blue")

def print_result(result: OptimizationResult, export_svg: str = None):
    # If exporting, use a wide console so it doesn't wrap/truncate
    console = Console(record=bool(export_svg), width=300 if export_svg else None)
    
    table = Table(title="Optimization Log")
    table.add_column("Pass", style="cyan")
    table.add_column("Gates Removed", justify="right", style="magenta")
    table.add_column("Time (ms)", justify="right", style="green")
    
    for p_name, g_rem, t_ms in result.pass_log:
        table.add_row(p_name, str(g_rem), f"{t_ms:.2f}")
        
    stats = f"""[bold]Stats:[/bold]
Gates: {result.original_gates} → {result.optimized_gates} (-{result.gate_reduction_pct:.1f}%)
Depth: {result.original_depth} → {result.optimized_depth} (-{result.depth_reduction_pct:.1f}%)"""

    console.print(Columns([render_circuit(result.original_circuit, "Original"), render_circuit(result.optimized_circuit, "Optimized")]))
    console.print()
    console.print(Columns([table, Panel(stats, title="Summary", border_style="green")]))

    if export_svg:
        console.save_svg(export_svg, title="QuantumGas Optimization Result")
        print(f"\n[+] Full un-truncated visualization saved to {export_svg}")
