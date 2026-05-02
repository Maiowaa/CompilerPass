import time
from quantumgas.ir.circuit import QuantumCircuit
from quantumgas.ir.dag import DAGCircuit
from quantumgas.passes.base import PassBase, AnalysisPass, TransformationPass
from quantumgas.passes.analysis.circuit_depth import CircuitDepth
from quantumgas.pass_manager.result import OptimizationResult

class PassManager:
    def __init__(self, max_iterations: int = 10):
        self.passes: list[PassBase] = []
        self.max_iterations = max_iterations
        self.available_analyses = {}
        
    def add_pass(self, p: PassBase) -> "PassManager":
        self.passes.append(p)
        return self
        
    def register_analysis(self, name: str, pass_cls: type[AnalysisPass]):
        self.available_analyses[name] = pass_cls
        
    def run(self, circuit: QuantumCircuit) -> OptimizationResult:
        dag = DAGCircuit.from_circuit(circuit)
        
        depth_pass = CircuitDepth()
        initial_depth = depth_pass.run(dag)
        initial_gates = len(circuit)
        
        result = OptimizationResult(
            original_circuit=circuit,
            optimized_circuit=circuit,
            original_gates=initial_gates,
            original_depth=initial_depth
        )
        
        analysis_cache = {}
        iteration = 0
        changed_in_loop = True
        
        while changed_in_loop and iteration < self.max_iterations:
            changed_in_loop = False
            iteration += 1
            
            for p in self.passes:
                for req in p.requires:
                    if req not in analysis_cache:
                        if req not in self.available_analyses:
                            raise ValueError(f"Analysis '{req}' required by {p.name} is not registered")
                        analysis_instance = self.available_analyses[req]()
                        analysis_cache[req] = analysis_instance.run(dag)
                
                start_time = time.time()
                gates_before = len([n for n in dag.nodes.values() if hasattr(n, 'gate')])
                
                if isinstance(p, AnalysisPass):
                    analysis_cache[p.name] = p.run(dag)
                elif isinstance(p, TransformationPass):
                    dag, changed = p.run(dag, analysis_cache)
                    
                    if changed:
                        changed_in_loop = True
                        preserved = set(p.preserves)
                        analysis_cache = {k: v for k, v in analysis_cache.items() if k in preserved}
                        
                end_time = time.time()
                gates_after = len([n for n in dag.nodes.values() if hasattr(n, 'gate')])
                
                if isinstance(p, TransformationPass) and changed:
                    gates_removed = gates_before - gates_after
                    elapsed_ms = (end_time - start_time) * 1000
                    result.pass_log.append((p.name, gates_removed, elapsed_ms))
                    
        result.optimized_circuit = dag.to_circuit()
        result.optimized_depth = depth_pass.run(dag)
        result.optimized_gates = len(result.optimized_circuit)
        
        if initial_gates > 0:
            result.gate_reduction_pct = (initial_gates - result.optimized_gates) / initial_gates * 100
        if initial_depth > 0:
            result.depth_reduction_pct = (initial_depth - result.optimized_depth) / initial_depth * 100
            
        return result
