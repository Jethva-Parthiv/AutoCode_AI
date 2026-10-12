# edges.py — Conditional Edge Routing for Autonomous Python Coding Agent

from state import State


def route_after_ast(state: State) -> str:
    """
    Evaluates AST syntax and import checks:
    - If AST valid, advances to test generation.
    - If AST fails and retries exhausted (>=3), terminates.
    - If AST fails and retries remain, routes to debugger.
    """
    if state.get("ast_valid", False):
        return "test_generator"
    if state.get("retries", 0) >= 3:
        print("⚠️ [Routing] Maximum retries reached on AST validation.")
        return "__end__"
    return "debugger"


def route_after_test(state: State) -> str:
    """
    Evaluates execution results:
    - If tests pass, advances to property-based fuzzing with Hypothesis.
    - If tests fail and retries remain, routes to debugger.
    - If max retries reached, proceeds forward to hypothesis.
    """
    if state.get("passed", False):
        return "hypothesis"
    if state.get("retries", 0) >= 3:
        print("⚠️ [Routing] Maximum retries reached on unit tests. Advancing to hypothesis.")
        return "hypothesis"
    return "debugger"


def route_after_hypothesis(state: State) -> str:
    """Hypothesis non-blocking check — proceeds directly to benchmarking."""
    return "benchmark"


def route_after_benchmark(state: State) -> str:
    """
    Evaluates benchmark results:
    - If code is too slow and retries remain, routes to debugger.
    - Otherwise, proceeds to explainer for final delivery.
    """
    error = state.get("error", "")
    if "too slow" in error.lower() or "optimize" in error.lower():
        if state.get("retries", 0) >= 3:
            return "explainer"
        return "debugger"
    return "explainer"
