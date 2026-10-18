# node_debugger.py — Node 8: Self-Healing Debugger

import re
import hashlib
from langchain_core.messages import HumanMessage, SystemMessage
from config import llm, memory_collection
from state import State


def debugger(state: State):
    """Diagnoses errors, patches the code, and indexes fixes into ChromaDB vector memory."""
    print(f"\n🔧 Debugger fixing (attempt {state['retries']+1})...")

    base_code = state["fixed_code"] if state.get("fixed_code") else state["code"]

    response = llm.invoke([
        SystemMessage(content="""You are a Python debugger.
Fix the exact error. Return ONLY fixed code — no markdown, no backticks."""),
        HumanMessage(content=f"""
CODE:
{base_code}
ERROR:
{state['error']}
Return complete fixed Python code only:
""")
    ])

    fixed = response.content
    fixed = re.sub(r"```python", "", fixed)
    fixed = re.sub(r"```", "", fixed)
    fixed = fixed.strip()

    try:
        stable_id = hashlib.md5(state["error"].encode()).hexdigest()[:8]
        memory_collection.add(
            documents=[f"BUG: {state['error']}\nFIX: {fixed}"],
            ids=[f"fix_{state['retries']}_{stable_id}"]
        )
        print("🧠 Stored in memory!")
    except Exception:
        pass

    return {"fixed_code": fixed, "retries": state["retries"] + 1}

