# node_coder.py — Node 2: Python Coder

import re
from langchain_core.messages import HumanMessage, SystemMessage
from config import llm, memory_collection
from state import State


def coder(state: State):
    """Writes Python code with type hints and docstrings, checking past fixes in ChromaDB."""
    print("\n💻 Coder writing code...")

    past_fixes = ""
    if state.get("error"):
        try:
            results = memory_collection.query(query_texts=[state["error"]], n_results=2)
            if results.get("documents") and results["documents"][0]:
                past_fixes = "\n".join(results["documents"][0])
                print("🧠 Found past fixes in memory!")
        except Exception:
            pass

    response = llm.invoke([
        SystemMessage(content="""You are an expert Python developer.
Write clean working Python code WITH type hints on every function.
Return ONLY the code — no explanation, no markdown, no backticks."""),
        HumanMessage(content=f"""
Task: {state['task']}
Plan to follow:
{state['plan']}
Previous error (fix this):
{state['error'] if state.get('error') else 'No errors yet — write fresh code'}
Reflection notes:
{state.get('reflection_notes', '') or 'None'}
Past fixes from memory:
{past_fixes if past_fixes else 'No past fixes available'}
Rules:
- Type hints on ALL functions
- Docstring on every function
- Keep it simple and readable
- MUST include demo calls inside: if __name__ == '__main__': that print results
Write complete working Python code only:
""")
    ])

    code = response.content
    code = re.sub(r"```python", "", code)
    code = re.sub(r"```", "", code)
    code = code.strip()

    print(f"Code written ({len(code.splitlines())} lines)")
    return {"code": code, "error": "", "fixed_code": "", "reflection_notes": ""}

