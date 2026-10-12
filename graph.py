# graph.py — Graph Builder for Autonomous Python Coding Agent

import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    raise RuntimeError(
        "python-dotenv is not installed. Run `pip install python-dotenv` then try again."
    )

_groq_key = os.environ.get("GROQ_API_KEY")
if not _groq_key:
    raise RuntimeError(
        "GROQ_API_KEY is not set. Please add GROQ_API_KEY=your_key to your .env file."
    )
os.environ["GROQ_API_KEY"] = _groq_key

from langgraph.graph import StateGraph, END
from state import State
from nodes import (
    planner, coder, ast_validator, test_generator,
    tester, hypothesis_tester, performance_benchmarker,
    debugger, explainer
)
from edges import (
    route_after_ast, route_after_test,
    route_after_hypothesis, route_after_benchmark
)


# ── BUILD GRAPH ───────────────────────────────────────────────────
def build_graph():
    builder = StateGraph(State)

    # 1. Register 9 Nodes
    builder.add_node("planner",        planner)
    builder.add_node("coder",          coder)
    builder.add_node("ast_validator",  ast_validator)
    builder.add_node("test_generator", test_generator)
    builder.add_node("tester",         tester)
    builder.add_node("hypothesis",     hypothesis_tester)
    builder.add_node("benchmark",      performance_benchmarker)
    builder.add_node("debugger",       debugger)
    builder.add_node("explainer",      explainer)

    # 2. Set Entry Point
    builder.set_entry_point("planner")

    # 3. Fixed Edges
    builder.add_edge("planner",        "coder")
    builder.add_edge("coder",          "ast_validator")
    builder.add_edge("test_generator", "tester")
    builder.add_edge("debugger",       "ast_validator")
    builder.add_edge("explainer",      END)

    # 4. Conditional Edges
    builder.add_conditional_edges(
        "ast_validator",
        route_after_ast,
        {
            "test_generator": "test_generator",
            "debugger":       "debugger",
            "__end__":        END
        }
    )

    builder.add_conditional_edges(
        "tester",
        route_after_test,
        {
            "hypothesis": "hypothesis",
            "debugger":   "debugger"
        }
    )

    builder.add_conditional_edges(
        "hypothesis",
        route_after_hypothesis,
        {
            "benchmark": "benchmark"
        }
    )

    builder.add_conditional_edges(
        "benchmark",
        route_after_benchmark,
        {
            "explainer": "explainer",
            "debugger":  "debugger"
        }
    )

    return builder.compile()


# ── COMPILED GRAPH INSTANCE ───────────────────────────────────────
graph = build_graph()


# ── INITIAL STATE HELPER ──────────────────────────────────────────
def get_initial_state(task: str) -> dict:
    return {
        "task":              task,
        "plan":              "",
        "code":              "",
        "test_result":       "",
        "error":             "",
        "fixed_code":        "",
        "final_code":        "",
        "explanation":       "",
        "retries":           0,
        "passed":            False,
        "ast_valid":         False,
        "generated_tests":   "",
        "hypothesis_result": "",
        "benchmark_ms":      0.0,
    }


# ── CLI TEST RUNNER ───────────────────────────────────────────────
if __name__ == "__main__":
    test_task = "Write a Python function to check if a string is a palindrome"
    print(f"\n{'='*60}")
    print(f"🎯 Running Task: {test_task}")
    print("="*60)

    result = graph.invoke(get_initial_state(test_task), {"recursion_limit": 35})

    print(f"\n{'='*60}")
    print("💻 Final Code:")
    print(result.get("final_code") or result.get("code"))
    print(f"\n{'='*60}")
    print("📖 Explanation:")
    print(result.get("explanation"))
    bms = result.get("benchmark_ms", 0.0)
    print(f"\n🌳 AST Valid:           {result.get('ast_valid', False)}")
    print(f"🎲 Hypothesis:          {result.get('hypothesis_result', 'N/A')}")
    print(f"⚡ Performance:         {bms:.2f}ms" if bms > 0 else "⚡ Performance:         Skipped")
    print(f"🔄 Total Debug Retries: {result.get('retries', 0)}")
    print(f"✅ Execution Passed:    {result.get('passed', False)}")
