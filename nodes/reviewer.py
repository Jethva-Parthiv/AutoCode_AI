# node_reviewer.py — Node 12: Code Reviewer & Polisher

import re
from langchain_core.messages import HumanMessage, SystemMessage
from config import llm
from state import State


def reviewer(state: State):
    """Polishes code formatting, docstrings, type hints, and generates educational explanation."""
    print("\n✨ Reviewer polishing + explaining...")
    code = state["fixed_code"] if state.get("fixed_code") else state["code"]

    response = llm.invoke([
        SystemMessage(content="""You are a senior Python developer and teacher.
Do TWO things and return in EXACTLY this format:
FINAL_CODE:
<complete polished code with docstrings and type hints>
EXPLANATION:
<simple explanation covering: what it does, how it works, time complexity, example usage>
"""),
        HumanMessage(content=f"Polish this code and explain it:\n{code}")
    ])

    content    = response.content
    final_code = ""
    explanation= ""

    if "FINAL_CODE:" in content and "EXPLANATION:" in content:
        parts      = content.split("EXPLANATION:")
        code_part  = parts[0].replace("FINAL_CODE:", "").strip()
        code_part  = re.sub(r"```python", "", code_part)
        code_part  = re.sub(r"```", "", code_part)
        final_code  = code_part.strip()
        explanation = parts[1].strip()
    else:
        final_code  = code
        explanation = content.strip()

    if not explanation:
        explanation = "Code completed successfully. See final code above."

    return {
        "final_code":  final_code,
        "explanation": explanation,
        "review":      "Polished and explained"
    }

