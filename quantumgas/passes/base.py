from typing import Any
from quantumgas.ir.dag import DAGCircuit

class PassBase:
    """Base class for all compiler passes."""
    name: str = "PassBase"
    requires: list[str] = []   # Names of analysis passes required
    preserves: list[str] = []  # Names of analyses preserved by this pass
    # Alternatively, preserves = 'all' could be supported

class AnalysisPass(PassBase):
    """An analysis pass extracts information from the DAG without modifying it."""
    
    def run(self, dag: DAGCircuit) -> Any:
        """Runs the analysis and returns the result."""
        raise NotImplementedError

class TransformationPass(PassBase):
    """A transformation pass modifies the DAG."""
    
    def run(self, dag: DAGCircuit, analysis: dict[str, Any]) -> tuple[DAGCircuit, bool]:
        """
        Runs the transformation pass.
        
        Args:
            dag: The DAG to transform.
            analysis: Dictionary of required analysis results.
            
        Returns:
            Tuple of (new_dag, changed).
        """
        raise NotImplementedError
