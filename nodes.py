# nodes.py — Core Nodes for Autonomous Python Coding Agent

import re
import subprocess
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from state import State

# ── LLM CONFIGURATION ─────────────────────────────────────────────
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)


# ──────────────────────────────────────────────────────────────────
# NODE 1 — PLANNER
# ──────────────────────────────────────────────────────────────────
def planner(state: State):
    """Breaks down the coding task into clear specifications and steps."""
    print("\n📋 [Planner] Analyzing task requirements...")
    response = llm.invoke([
        SystemMessage(content="You are a software architect. Break coding tasks into structured steps."),
        HumanMessage(content=f"""
Break this coding task into clear implementation steps:
Task: {state['task']}

Reply with:
1. Function objective and scope
2. Expected input and output formats
3. Edge cases to handle
4. Step-by-step logic
""")
    ])
    print("📋 [Planner] Blueprint ready.")
    return {"plan": response.content}


# ──────────────────────────────────────────────────────────────────
# NODE 2 — CODER
# ──────────────────────────────────────────────────────────────────
def coder(state: State):
    """Generates Python code based on the generated plan."""
    print("\n💻 [Coder] Writing Python code...")
    response = llm.invoke([
        SystemMessage(content="""You are an expert Python developer.
Write clean, working Python code with type hints and docstrings.
Return ONLY valid Python code — no markdown blocks, no backticks, no explanations."""),
        HumanMessage(content=f"""
Task: {state['task']}

Plan to follow:
{state['plan']}

Requirements:
- Add type hints to all function signatures
- Include a descriptive docstring
- Include a runnable demo inside: if __name__ == '__main__': with sample print outputs
Write complete working Python code only:
""")
    ])

    code = response.content
    code = re.sub(r"^```(?:python)?\n?", "", code, flags=re.MULTILINE)
    code = re.sub(r"```$", "", code, flags=re.MULTILINE)
    code = code.strip()

    print(f"💻 [Coder] Code generated ({len(code.splitlines())} lines).")
    return {"code": code, "error": "", "fixed_code": ""}


# ──────────────────────────────────────────────────────────────────
# NODE 3 — TESTER
# ──────────────────────────────────────────────────────────────────
def tester(state: State):
    """Executes the Python code in a subprocess to verify runtime behavior."""
    print("\n🧪 [Tester] Running code execution test...")
    code_to_run = state["fixed_code"] if state.get("fixed_code") else state["code"]

    try:
        result = subprocess.run(
            ["python", "-c", code_to_run],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode == 0:
            if not result.stdout.strip():
                print("❌ [Tester] Code ran without error, but produced no stdout.")
                return {
                    "test_result": "",
                    "error": "Code ran successfully but produced no output. Please ensure demo calls inside `if __name__ == '__main__':` print results.",
                    "passed": False
                }
            print("✅ [Tester] Execution test passed!")
            return {
                "test_result": result.stdout,
                "error": "",
                "passed": True,
                "code": code_to_run,
                "fixed_code": ""
            }
        else:
            print(f"❌ [Tester] Execution failed: {result.stderr[:100]}")
            return {
                "test_result": "",
                "error": result.stderr,
                "passed": False
            }

    except subprocess.TimeoutExpired:
        print("❌ [Tester] Execution timed out after 10 seconds.")
        return {
            "test_result": "",
            "error": "Execution timed out after 10 seconds (possible infinite loop).",
            "passed": False
        }
    except Exception as e:
        return {
            "test_result": "",
            "error": str(e),
            "passed": False
        }


# ──────────────────────────────────────────────────────────────────
# NODE 4 — DEBUGGER
# ──────────────────────────────────────────────────────────────────
def debugger(state: State):
    """Diagnoses runtime errors and patches the code."""
    attempt = state.get("retries", 0) + 1
    print(f"\n🔧 [Debugger] Fixing code (Attempt {attempt}/3)...")
    base_code = state["fixed_code"] if state.get("fixed_code") else state["code"]

    response = llm.invoke([
        SystemMessage(content="""You are a Python debugging specialist.
Diagnose the error and return ONLY the fully corrected, runnable Python code.
Do not include markdown backticks or explanations."""),
        HumanMessage(content=f"""
Target Task: {state['task']}

Current Code:
{base_code}

Error / Traceback:
{state['error']}

Fix the issue completely. Return only complete working Python code:
""")
    ])

    fixed = response.content
    fixed = re.sub(r"^```(?:python)?\n?", "", fixed, flags=re.MULTILINE)
    fixed = re.sub(r"```$", "", fixed, flags=re.MULTILINE)
    fixed = fixed.strip()

    return {
        "fixed_code": fixed,
        "retries": attempt
    }


# ──────────────────────────────────────────────────────────────────
# NODE 5 — EXPLAINER
# ──────────────────────────────────────────────────────────────────
def explainer(state: State):
    """Formats the final verified code and provides documentation and explanation."""
    print("\n📖 [Explainer] Generating final code documentation...")
    code = state["fixed_code"] if state.get("fixed_code") else state["code"]

    response = llm.invoke([
        SystemMessage(content="""You are a senior technical writer and Python educator.
Format your response in two parts:
1. Complete polished Python code
2. Clear explanation including approach, time/space complexity, and example usage."""),
        HumanMessage(content=f"""
Task: {state['task']}

Final Code:
{code}

Execution Output:
{state.get('test_result', 'N/A')}

Explain this solution clearly.
""")
    ])

    return {
        "final_code": code,
        "explanation": response.content.strip()
    }
