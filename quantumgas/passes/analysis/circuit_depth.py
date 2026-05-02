from quantumgas.passes.base import AnalysisPass
from quantumgas.ir.dag import DAGCircuit

class CircuitDepth(AnalysisPass):
    name = "circuit_depth"

    def run(self, dag: DAGCircuit) -> int:
        return len(dag.layers())
