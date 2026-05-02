# QuantumGas — LLVM-Inspired Pass Manager for Quantum Circuits

An end-to-end quantum circuit compiler pass pipeline built from scratch in Python, explicitly mirroring LLVM's pass manager architecture, but applied to quantum gates instead of classical IR.

---

## Background & Motivation

LLVM's power comes from its composable, analysis-preserving pass pipeline:
- Each pass runs on a well-defined IR (LLVM IR → our **DAGCircuit IR**)
- Passes declare what they **require** (analysis) and what they **preserve**
- A **Pass Manager** orchestrates sequencing, fixpoint loops, and invalidation

We'll replicate this exact structure for quantum circuits, giving each optimization pass a first-class identity with:
- **Analysis passes**: build commutation graph, compute qubit lifetimes, circuit depth
- **Transformation passes**: gate cancellation, rotation merging, depth reduction
- **Pass Manager**: sequential + fixpoint loop scheduling (analogous to `llvm::FunctionPassManager`)

---

## Project Structure

```
CompilerGas/
├── quantumgas/
│   ├── __init__.py
│   ├── ir/
│   │   ├── __init__.py
│   │   ├── gate.py          # Gate primitives + matrix representations
│   │   ├── circuit.py       # QuantumCircuit: list-of-instructions frontend
│   │   └── dag.py           # DAGCircuit: the canonical IR (nodes = gates, edges = qubit deps)
│   ├── passes/
│   │   ├── __init__.py
│   │   ├── base.py          # PassBase, AnalysisPass, TransformationPass
│   │   ├── analysis/
│   │   │   ├── commutation_graph.py   # Builds a commutation relation graph
│   │   │   ├── circuit_depth.py       # Computes critical path / layer depth
│   │   │   └── qubit_lifetime.py      # First use → last use per qubit
│   │   └── transform/
│   │       ├── identity_removal.py    # Remove no-op gates (I, global phase)
│   │       ├── self_inverse_cancel.py # H·H=I, X·X=I, CX·CX=I cancellation
│   │       ├── inverse_cancel.py      # Generalised: A · A† = I cancellation
│   │       ├── rotation_merge.py      # Rz(a)·Rz(b) → Rz(a+b), handles Rx/Ry too
│   │       ├── commutation_reorder.py # Use commutation graph to pull gates together
│   │       └── peephole.py            # Template matching: fixed 2/3-gate window rewrites
│   ├── pass_manager/
│   │   ├── __init__.py
│   │   ├── manager.py        # PassManager: runs passes, manages analysis cache
│   │   ├── pipeline.py       # Named built-in pipelines (O0, O1, O2, O3)
│   │   └── result.py         # OptimizationResult: before/after stats, pass log
│   ├── frontend/
│   │   ├── __init__.py
│   │   ├── qasm_parser.py    # Minimal OpenQASM 2.0 parser → QuantumCircuit
│   │   └── qiskit_bridge.py  # Qiskit QuantumCircuit ↔ our DAGCircuit
│   └── viz/
│       ├── __init__.py
│       └── ascii_render.py   # Rich terminal rendering of circuits and pass stats
├── examples/
│   ├── bell_state.qasm
│   ├── grover_2q.qasm
│   ├── qft_4q.qasm
│   └── demo.py               # Showcase all passes on all examples
├── tests/
│   ├── test_dag.py
│   ├── test_passes.py
│   └── test_pipeline.py
├── requirements.txt
└── README.md
```

---

## Proposed Changes

### 1. IR Layer — `quantumgas/ir/`

#### [NEW] `gate.py`
Define the `Gate` dataclass with:
- `name: str`, `qubits: tuple[int, ...]`, `params: tuple[float, ...]`
- `matrix: np.ndarray` (2^n × 2^n unitary)
- Class methods for all standard gates: `H`, `X`, `Y`, `Z`, `S`, `T`, `CX`, `CZ`, `Rz`, `Rx`, `Ry`, `U3`
- `is_self_inverse()`, `adjoint()` helpers

#### [NEW] `circuit.py`
`QuantumCircuit`: a simple ordered list of `Gate` operations — the human-facing frontend IR, analogous to LLVM's C++ source before lowering.

#### [NEW] `dag.py`
`DAGCircuit`: the canonical **mid-level IR** used by all passes. Mirrors LLVM IR.
- Nodes = `GateNode` (gate + unique ID)
- Directed edges = qubit dependency (node A → node B means B must execute after A on that qubit)
- Special `Input`/`Output` sentinel nodes per qubit
- Methods: `topological_sort()`, `layers()` (for depth), `successors_on_qubit()`, `predecessors_on_qubit()`
- `to_circuit()` / `from_circuit()` round-trip

---

### 2. Pass Infrastructure — `quantumgas/passes/`

#### [NEW] `base.py`
```python
class PassBase:
    name: str
    requires: list[str]   # names of analysis passes needed
    preserves: list[str]  # which analyses survive this pass

class AnalysisPass(PassBase):
    def run(self, dag: DAGCircuit) -> Any: ...   # returns analysis result

class TransformationPass(PassBase):
    def run(self, dag: DAGCircuit, analysis: dict) -> tuple[DAGCircuit, bool]: ...
    # returns (new_dag, changed: bool)
```
> **This is the core LLVM analogy**: passes declare dependencies and preservation explicitly, enabling the pass manager to cache and invalidate analysis results.

---

### 3. Analysis Passes

#### [NEW] `analysis/commutation_graph.py`
Builds an undirected graph where nodes are gate IDs and an edge means "these gates commute". Uses a hardcoded commutation table (based on Qiskit's `StandardGateCommutations`):
- H commutes with H (trivially)
- Rz commutes with Rz on same qubit
- CX commutes with CX (same control)
- Z commutes with CX (on control qubit)
- X commutes with CX (on target qubit)
- Gates on disjoint qubits always commute

#### [NEW] `analysis/circuit_depth.py`
Computes the critical path through the DAG — the **circuit depth** (number of gate layers in parallel execution). Uses longest-path BFS from input nodes.

#### [NEW] `analysis/qubit_lifetime.py`
For each qubit, tracks `(first_gate_index, last_gate_index)` — useful for idle qubit detection and future scheduling passes.

---

### 4. Transformation Passes

#### [NEW] `transform/identity_removal.py`
Removes gates whose matrix is (up to global phase) the identity. Handles `I`, `Rz(0)`, `Rx(0)`, `U3(0,0,0)`.

#### [NEW] `transform/self_inverse_cancel.py`  ← **Gate Cancellation**
Scans each qubit's linear sequence. If gate G appears twice with no intervening non-commuting gate, removes both. Covers:
- `H · H = I`
- `X · X = I`  
- `Y · Y = I`
- `Z · Z = I`
- `CX · CX = I`
- `CZ · CZ = I`
- `S† · S = I`, `S · S† = I`

#### [NEW] `transform/inverse_cancel.py`  ← **Generalised Cancellation**
More powerful: for any gate G, checks if the immediate successor on all qubits is `G†` (adjoint). Uses matrix multiplication to verify `G · G† ≈ I`.

#### [NEW] `transform/rotation_merge.py`  ← **Rotation Merging**
Merges consecutive same-axis rotation gates:
- `Rz(θ₁) · Rz(θ₂)` → `Rz(θ₁ + θ₂)`, remove if sum ≈ 0
- `Rx(θ₁) · Rx(θ₂)` → `Rx(θ₁ + θ₂)`, similarly for Ry
- Key for variational quantum algorithms (VQE, QAOA)

#### [NEW] `transform/commutation_reorder.py`  ← **Commutation Rules**
Uses the `CommutationGraph` analysis result:
1. For each gate G, walk forward in the qubit sequence
2. If the next gate commutes with G, tentatively swap them in the DAG
3. After swapping, check if G is now adjacent to its inverse → cancel both
4. Repeat until fixpoint

This is the core "push gates past commuting neighbors to find cancel partners" logic.

#### [NEW] `transform/peephole.py`  ← **Circuit Depth Reduction (Peephole)**
Template-based rewrite rules on fixed-size windows:
- `H · Rz(θ) · H` → `Rx(θ)` (basis change identity)
- `CX · (I⊗H)` → `(H⊗I) · CZ` (CX/CZ equivalence)
- `Rz(π) · X` → `Y · (global phase)` (Pauli identity)
- `T · T` → `S`, `S · S` → `Z` (T-gate count reduction)
- `CX · CX · CX` (same qubits, alternating control) = SWAP rewrite

---

### 5. Pass Manager — `quantumgas/pass_manager/`

#### [NEW] `manager.py`
```python
class PassManager:
    def add_pass(self, p: PassBase) -> "PassManager"
    def run(self, circuit: QuantumCircuit) -> OptimizationResult
```
Internally:
1. Lower `QuantumCircuit` → `DAGCircuit`
2. For each pass in order:
   - Check `requires` → run missing analyses, cache results
   - Run the pass
   - If transformation changed DAG → invalidate non-preserved analyses
3. Return `DAGCircuit` → `QuantumCircuit` + stats

**Fixpoint loop**: if any transformation pass returns `changed=True`, the entire transformation block re-runs (up to `max_iterations=10`). Mirrors LLVM's `runUntilChange()` pattern.

#### [NEW] `pipeline.py`
Named pipelines mirroring LLVM's `-O0` through `-O3`:

| Level | Passes Included |
|-------|----------------|
| O0    | identity_removal |
| O1    | O0 + self_inverse_cancel + rotation_merge |
| O2    | O1 + inverse_cancel + commutation_reorder (fixpoint) |
| O3    | O2 + peephole (fixpoint) |

#### [NEW] `result.py`
`OptimizationResult` dataclass:
- `original_gates`, `optimized_gates`, `gate_reduction_%`
- `original_depth`, `optimized_depth`, `depth_reduction_%`
- `pass_log: list[(pass_name, gates_removed, time_ms)]`
- `original_circuit`, `optimized_circuit`

---

### 6. Frontend — `quantumgas/frontend/`

#### [NEW] `qasm_parser.py`
Hand-written recursive-descent parser for OpenQASM 2.0 subset:
- Parses: `qreg`, `creg`, `h`, `x`, `y`, `z`, `cx`, `cz`, `rz`, `rx`, `ry`, `t`, `tdg`, `s`, `sdg`, `u3`
- Outputs: `QuantumCircuit`

#### [NEW] `qiskit_bridge.py`
Optional bridge: if Qiskit is installed, converts `qiskit.QuantumCircuit` ↔ our `DAGCircuit` using Qiskit's `circuit_to_dag`.

---

### 7. Visualization — `quantumgas/viz/`

#### [NEW] `ascii_render.py`
Rich terminal rendering using the `rich` library:
- Side-by-side ASCII circuit diagrams (before vs. after)
- Color-coded pass log table (pass name | gates removed | depth change | time)
- Stats panel with reduction percentages

---

### 8. Examples & Demo

#### [NEW] `examples/*.qasm`
Three circuits of increasing complexity:
- `bell_state.qasm` — 2-qubit, 3 gates
- `grover_2q.qasm` — 4-qubit Grover oracle with redundant gates
- `qft_4q.qasm` — 4-qubit QFT (tests rotation merging heavily)

#### [NEW] `examples/demo.py`
Rich CLI demo:
```
$ python examples/demo.py --circuit qft_4q.qasm --opt-level O3
```
Shows animated pass-by-pass transformation with circuit diagram before/after each pass.

---

## Open Questions

> [!IMPORTANT]
> **Frontend preference**: Do you want to use **Qiskit's** `QuantumCircuit` as the input format (requires `pip install qiskit`), or a **standalone custom QASM parser** with no Qiskit dependency? The plan supports both, but the primary demo should favor one. My recommendation: **custom QASM parser as primary** + optional Qiskit bridge.

> [!IMPORTANT]
> **Dependency scope**: Should this be a **zero-dependency project** (only `numpy` + `rich`), or is installing `qiskit`, `networkx`, etc. acceptable? Zero-dependency makes it more educational and portable.

> [!NOTE]
> **Peephole templates**: The plan includes ~5 template rewrites. Want me to add more advanced ones (e.g., Solovay-Kitaev approximation, clifford+T reduction)?

> [!NOTE]
> **Testing**: Should I include `pytest` unit tests, or just the runnable examples?

---

## Verification Plan

### Automated Tests
```bash
pytest tests/ -v
# Expected: all gate cancellation, rotation merging, commutation, and pipeline tests pass
```

### Correctness Check
Each optimization pass verifies that the full unitary matrix of the circuit is preserved (up to global phase) via `numpy.allclose(U_before, e^iφ · U_after)`.

### Demo Run
```bash
python examples/demo.py --circuit examples/qft_4q.qasm --opt-level O3
# Should show:
# - Gate count: 32 → ~18 (≈44% reduction)
# - Circuit depth: 16 → ~9 (≈44% reduction)
```
