# state.py — Shared State for Autonomous Python Coding Agent

from typing import TypedDict


class State(TypedDict):
    task:              str    # Original user request
    plan:              str    # Step-by-step implementation blueprint
    code:              str    # Generated Python code
    test_result:       str    # Execution stdout/stderr and test output
    error:             str    # Runtime error traceback if failed
    fixed_code:        str    # Patched code from debugger
    final_code:        str    # Final verified output code
    explanation:       str    # Natural language explanation of the solution
    retries:           int    # Counter for debugging attempts
    passed:            bool   # Boolean flag indicating execution success
    ast_valid:         bool   # Boolean flag for AST syntax & import validation
    generated_tests:   str    # Auto-generated unit tests with assertions
    hypothesis_result: str    # Outcome of property-based fuzz tests
    benchmark_ms:      float  # Execution latency across 1,000 iterations (ms)
