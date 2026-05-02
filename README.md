# QuantumGas ⚛️💨

**An LLVM-Inspired Pass Manager for Quantum Circuits**

QuantumGas is an end-to-end quantum circuit compiler pipeline built from scratch in Python. It explicitly mirrors the powerful, composable architecture of the classical [LLVM pass manager](https://llvm.org/docs/Passes.html), but applies it directly to quantum gates. 

This project explores how classical compiler infrastructure techniques—like Intermediate Representations (IR), Directed Acyclic Graphs (DAGs), decoupled Analysis and Transformation passes, and iterative fixpoint optimization loops—can be used to aggressively optimize quantum circuits.

## Features

- **Zero-Dependency Architecture**: Built entirely with `numpy` and `rich`. No heavy quantum computing SDKs required, making it fast and educational.
- **Custom Frontend**: Includes a recursive-descent parser for an OpenQASM 2.0 subset.
- **DAG IR**: Circuits are internally lowered to a canonical `DAGCircuit` representation, making dependency tracking and instruction reordering safe and natural.
- **Rich Visualization**: Side-by-side terminal visualizations of circuit transformations and detailed pass-by-pass statistics.

## Optimization Passes

Just like `-O1`, `-O2`, and `-O3` in `clang`, QuantumGas groups passes into incremental pipelines.

### Analysis Passes
Passes that declare what they require and preserve, extracting metadata without mutating the circuit:
- `CommutationGraph`: Tracks commuting gates to allow safe topological reordering.
- `CircuitDepth`: Calculates execution depth (critical path).
- `QubitLifetime`: Tracks gate bounds and liveness per qubit.

### Transformation Passes
- `IdentityRemoval`: Drops identity matrices and empty rotations (e.g., $Rz(0)$).
- `SelfInverseCancel`: Scans the DAG for adjacent self-canceling pairs (e.g., $H \cdot H \to I$).
- `InverseCancel`: General cancellation of $G \cdot G^\dagger \to I$.
- `RotationMerge`: Fuses consecutive same-axis rotations (e.g., $Rz(\theta_1) \cdot Rz(\theta_2) \to Rz(\theta_1 + \theta_2)$).
- `CommutationReorder`: Pushes commuting gates past each other to uncover hidden cancellation opportunities.
- `Peephole`: Template-based rewrites for common patterns (e.g., $T \cdot T \to S$, $H \cdot Rz \cdot H \to Rx$).

## Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/QuantumGas.git
cd QuantumGas

# Set up a virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies (numpy, rich)
pip install -r requirements.txt
```

## Quick Start

You can run the built-in demo to watch the Pass Manager optimize an unoptimized 4-qubit Quantum Fourier Transform (QFT) circuit:

```bash
python examples/demo.py --circuit examples/qft_4q.qasm --opt-level O3
```

**Exporting High-Res Visualizations:**
If your terminal wraps the ASCII circuit, you can export a full SVG visualization of the pass manager's results:

```bash
python examples/demo.py --circuit examples/qft_4q.qasm --opt-level O3 --export-svg quantum_circuit_viz.svg
```

## Running Tests

QuantumGas includes a robust suite of unit tests for the IR layer, analyses, and transformation passes. To run them:

```bash
pytest tests/
```

## License

MIT License
