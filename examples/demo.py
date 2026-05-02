import argparse
import sys
import os

# Add parent dir to path to allow running directly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from quantumgas.frontend.qasm_parser import QASMParser
from quantumgas.pass_manager.pipeline import get_pipeline
from quantumgas.viz.ascii_render import print_result

def main():
    parser = argparse.ArgumentParser(description="QuantumGas Compiler Pass Demo")
    parser.add_argument("--circuit", type=str, required=True, help="Path to QASM file")
    parser.add_argument("--opt-level", type=str, default="O3", choices=["O0", "O1", "O2", "O3"], help="Optimization level")
    parser.add_argument("--export-svg", type=str, default=None, help="Export visualization to SVG file")
    
    args = parser.parse_args()
    
    print(f"Parsing {args.circuit}...")
    qasm_parser = QASMParser()
    try:
        circuit = qasm_parser.parse_file(args.circuit)
    except FileNotFoundError:
        print(f"Error: File {args.circuit} not found.")
        sys.exit(1)
        
    print(f"Running Pass Manager at {args.opt_level}...")
    pm = get_pipeline(args.opt_level)
    
    result = pm.run(circuit)
    
    print_result(result, args.export_svg)

if __name__ == "__main__":
    main()
