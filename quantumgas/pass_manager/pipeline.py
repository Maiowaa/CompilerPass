from quantumgas.pass_manager.manager import PassManager
from quantumgas.passes.analysis.commutation_graph import CommutationGraph
from quantumgas.passes.analysis.circuit_depth import CircuitDepth
from quantumgas.passes.analysis.qubit_lifetime import QubitLifetime

from quantumgas.passes.transform.identity_removal import IdentityRemoval
from quantumgas.passes.transform.self_inverse_cancel import SelfInverseCancel
from quantumgas.passes.transform.inverse_cancel import InverseCancel
from quantumgas.passes.transform.rotation_merge import RotationMerge
from quantumgas.passes.transform.commutation_reorder import CommutationReorder
from quantumgas.passes.transform.peephole import Peephole

def get_pipeline(level: str) -> PassManager:
    pm = PassManager()
    
    pm.register_analysis("commutation_graph", CommutationGraph)
    pm.register_analysis("circuit_depth", CircuitDepth)
    pm.register_analysis("qubit_lifetime", QubitLifetime)
    
    if level in {"O0", "O1", "O2", "O3"}:
        pm.add_pass(IdentityRemoval())
        
    if level in {"O1", "O2", "O3"}:
        pm.add_pass(SelfInverseCancel())
        pm.add_pass(RotationMerge())
        
    if level in {"O2", "O3"}:
        pm.add_pass(InverseCancel())
        pm.add_pass(CommutationReorder())
        
    if level == "O3":
        pm.add_pass(Peephole())
        
    return pm
