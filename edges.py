# edges.py — Conditional Edge Routing for Autonomous Python Coding Agent

from state import State


def route_after_test(state: State) -> str:
    """
    Evaluates execution results:
    - If tests pass, routes to explainer for final delivery.
    - If tests fail and retries are under 3, routes to debugger.
    - If max retries reached, proceeds to explainer with the current state.
    """
    if state["passed"]:
        return "explainer"
    if state.get("retries", 0) >= 3:
        print("⚠️ [Routing] Maximum retries (3) reached. Proceeding to explainer.")
        return "explainer"
    return "debugger"
