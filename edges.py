# edges.py — Conditional Edge Routing for Autonomous Python Coding Agent

from langgraph.graph import END
from state import State


def route_after_ast(state: State) -> str:
    """
    Evaluates AST syntax and import checks:
    - If AST valid, advances to test generation.
    - If AST fails and retries exhausted (>=3), terminates gracefully.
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
    - If tests pass, routes to explainer for final delivery.
    - If tests fail and retries are under 3, routes to debugger.
    - If max retries reached, proceeds to explainer.
    """
    if state.get("passed", False):
        return "explainer"
    if state.get("retries", 0) >= 3:
        print("⚠️ [Routing] Maximum retries (3) reached. Proceeding to explainer.")
        return "explainer"
    return "debugger"
