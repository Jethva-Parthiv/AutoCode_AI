# node_test_generator.py — Node 4: Automated Test Generator

import re
from langchain_core.messages import HumanMessage, SystemMessage
from config import llm
from state import State


def test_generator(state: State):
    """Generates runnable assert-based Python test suites covering normal and edge cases."""
    print("\n🧬 Test Generator creating tests...")
    code = state["fixed_code"] if state.get("fixed_code") else state["code"]

    response = llm.invoke([
        SystemMessage(content="""You are a Python testing expert.
Return ONLY runnable Python test code — no markdown, no backticks."""),
        HumanMessage(content=f"""
Generate test cases for this code:
TASK: {state['task']}
CODE:
{code}
Rules:
- Copy ALL function definitions inline — do NOT import from files
- Cover: normal cases, edge cases, large input
- Call each test function at the bottom to run them
- Do NOT use unittest or sys — just plain assert statements
- Print "All tests passed!" at the end if successful
Return ONLY runnable Python code:
""")
    ])

    tests = response.content
    tests = re.sub(r"```python", "", tests)
    tests = re.sub(r"```", "", tests)
    tests = tests.strip()

    print(f"Generated {tests.count('def test_')} test functions")
    return {"generated_tests": tests}

