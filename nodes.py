# nodes.py — Core Nodes for Autonomous Python Coding Agent

import os
import ast
import re
import hashlib
import subprocess
import importlib.util

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
import chromadb

from state import State

# ── LLM & MEMORY CONFIGURATION ────────────────────────────────────
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)

chroma_client = chromadb.Client()
memory_collection = chroma_client.get_or_create_collection("bug_fixes")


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
    """Generates Python code, referencing ChromaDB memory for past fixes."""
    print("\n💻 [Coder] Writing Python code...")

    past_fixes = ""
    if state.get("error"):
        try:
            results = memory_collection.query(query_texts=[state["error"]], n_results=2)
            if results.get("documents") and results["documents"][0]:
                past_fixes = "\n".join(results["documents"][0])
                print("🧠 [Coder] Retrieved past fixes from ChromaDB memory!")
        except Exception:
            pass

    response = llm.invoke([
        SystemMessage(content="""You are an expert Python developer.
Write clean, working Python code with type hints and docstrings.
Return ONLY valid Python code — no markdown blocks, no backticks, no explanations."""),
        HumanMessage(content=f"""
Task: {state['task']}

Plan to follow:
{state['plan']}

Previous error (if any):
{state['error'] if state.get('error') else 'No errors yet — write fresh code'}

Past fixes from memory:
{past_fixes if past_fixes else 'No past fixes available'}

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
# NODE 3 — AST VALIDATOR
# ──────────────────────────────────────────────────────────────────
def ast_validator(state: State):
    """Validates Python syntax and detects hallucinated imports via AST."""
    print("\n🌳 [AST Validator] Checking syntax and module imports...")
    code = state["fixed_code"] if state.get("fixed_code") else state["code"]

    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        print(f"❌ [AST Validator] Syntax error: {e}")
        return {
            "ast_valid": False,
            "error": f"SyntaxError at line {e.lineno}: {e.msg}"
        }

    # Detect unavailable or hallucinated imports before running subprocess
    hallucinated_imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                base = alias.name.split(".")[0]
                try:
                    found = importlib.util.find_spec(base) is not None
                except (ImportError, ValueError, ModuleNotFoundError):
                    found = False
                if not found:
                    hallucinated_imports.append(base)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                base = node.module.split(".")[0]
                try:
                    found = importlib.util.find_spec(base) is not None
                except (ImportError, ValueError, ModuleNotFoundError):
                    found = False
                if not found:
                    hallucinated_imports.append(base)

    if hallucinated_imports:
        unknown = list(set(hallucinated_imports))
        print(f"❌ [AST Validator] Hallucinated/unavailable imports: {unknown}")
        return {
            "ast_valid": False,
            "error": f"Unknown or unavailable imports detected: {unknown}. Use only Python standard library modules."
        }

    print("✅ [AST Validator] AST check passed!")
    return {"ast_valid": True}


# ──────────────────────────────────────────────────────────────────
# NODE 4 — TEST GENERATOR
# ──────────────────────────────────────────────────────────────────
def test_generator(state: State):
    """Autonomously writes comprehensive assert-based test suites."""
    print("\n🧬 [Test Generator] Generating unit tests...")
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
- Cover normal cases, edge cases, and boundary inputs
- Call each test function at the bottom to execute them
- Use plain `assert` statements (no external test runners needed)
- Print "All tests passed!" at the end if successful
Return ONLY runnable Python code:
""")
    ])

    tests = response.content
    tests = re.sub(r"^```(?:python)?\n?", "", tests, flags=re.MULTILINE)
    tests = re.sub(r"```$", "", tests, flags=re.MULTILINE)
    tests = tests.strip()

    print(f"🧬 [Test Generator] Generated {tests.count('def test_')} test functions.")
    return {"generated_tests": tests}


# ──────────────────────────────────────────────────────────────────
# NODE 5 — TESTER
# ──────────────────────────────────────────────────────────────────
def tester(state: State):
    """Executes the code and generated test suite in an isolated subprocess."""
    print("\n🧪 [Tester] Running execution and generated tests...")
    code_to_run = state["fixed_code"] if state.get("fixed_code") else state["code"]

    try:
        # Run base code
        result = subprocess.run(
            ["python", "-c", code_to_run],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0:
            print(f"❌ [Tester] Code execution failed: {result.stderr[:100]}")
            return {
                "test_result": "",
                "error": result.stderr,
                "passed": False
            }

        if not result.stdout.strip():
            print("❌ [Tester] No output produced.")
            return {
                "test_result": "",
                "error": "Code executed but produced no stdout. Add print statements inside `if __name__ == '__main__':`.",
                "passed": False
            }

        # Run auto-generated test suite if available
        test_output = ""
        if state.get("generated_tests"):
            try:
                test_run = subprocess.run(
                    ["python", "-c", state["generated_tests"]],
                    capture_output=True,
                    text=True,
                    timeout=15
                )
                if test_run.returncode == 0:
                    test_output = "✅ Generated unit tests passed:\n" + test_run.stdout
                else:
                    test_output = f"⚠️ Generated tests failed:\n{test_run.stderr[:250]}"
            except Exception as e:
                test_output = f"Test execution error: {e}"

        print("✅ [Tester] Execution passed!")
        return {
            "test_result": result.stdout + "\n" + test_output,
            "error": "",
            "passed": True,
            "code": code_to_run,
            "fixed_code": ""
        }

    except subprocess.TimeoutExpired:
        print("❌ [Tester] Execution timed out.")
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
# NODE 6 — DEBUGGER
# ──────────────────────────────────────────────────────────────────
def debugger(state: State):
    """Diagnoses errors, patches code, and records fixes into ChromaDB."""
    attempt = state.get("retries", 0) + 1
    print(f"\n🔧 [Debugger] Fixing code (Attempt {attempt}/3)...")
    base_code = state["fixed_code"] if state.get("fixed_code") else state["code"]

    response = llm.invoke([
        SystemMessage(content="""You are a Python debugging specialist.
Fix the error completely. Return ONLY valid Python code — no markdown, no backticks."""),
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

    # Store bug-fix pair in ChromaDB vector memory for future recall
    try:
        stable_id = hashlib.md5(state["error"].encode()).hexdigest()[:8]
        memory_collection.add(
            documents=[f"BUG: {state['error']}\nFIX: {fixed}"],
            ids=[f"fix_{attempt}_{stable_id}"]
        )
        print("🧠 [Debugger] Stored fix in ChromaDB memory!")
    except Exception:
        pass

    return {
        "fixed_code": fixed,
        "retries": attempt
    }


# ──────────────────────────────────────────────────────────────────
# NODE 7 — EXPLAINER
# ──────────────────────────────────────────────────────────────────
def explainer(state: State):
    """Formats final verified code and provides documentation and complexity analysis."""
    print("\n📖 [Explainer] Generating final documentation...")
    code = state["fixed_code"] if state.get("fixed_code") else state["code"]

    response = llm.invoke([
        SystemMessage(content="""You are a senior technical writer and Python educator.
Explain the solution clearly, covering approach, time/space complexity, and example usage."""),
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
