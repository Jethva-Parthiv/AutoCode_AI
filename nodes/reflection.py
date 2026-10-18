# node_reflection.py — Node 11: Senior Engineer Self-Reflection

import re
from langchain_core.messages import HumanMessage, SystemMessage
from config import llm
from state import State


def self_reflection(state: State):
    """Critiques generated code as a senior engineer, assigning confidence scores and feedback."""
    print("\n🪞 Self Reflection...")
    code = state["fixed_code"] if state.get("fixed_code") else state["code"]

    response = llm.invoke([
        SystemMessage(content="""You are a senior Python engineer.
Reply in EXACTLY this format:
CONFIDENCE: <1-10>
APPROVED: <YES or NO>
ISSUES: <list or NONE>
NOTES: <one sentence>"""),
        HumanMessage(content=f"Review this code:\nTASK: {state['task']}\nCODE:\n{code}")
    ])

    reflection = response.content.strip()
    lines_map  = {}
    for line in reflection.splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            lines_map[key.strip().upper()] = val.strip()

    required = {"CONFIDENCE", "APPROVED", "ISSUES", "NOTES"}
    if not required.issubset(lines_map):
        missing = sorted(required - set(lines_map.keys()))
        print(f"❌ Reflection response missing fields: {missing}")
        return {
            "reflection_ok": False,
            "reflection_notes": "Reflection response was incomplete.",
            "confidence_score": 0,
            "error": f"Malformed reflection response. Missing: {', '.join(missing)}",
            "reflection_retries": state.get("reflection_retries", 0) + 1,
        }

    try:
        confidence_match = re.search(r"\d+", lines_map["CONFIDENCE"])
        confidence = int(confidence_match.group()) if confidence_match else 0
    except Exception:
        confidence = 0

    approved = lines_map["APPROVED"].strip().upper() == "YES"

    issues_text = lines_map["ISSUES"].strip()
    notes = lines_map["NOTES"].strip()

    has_issues = bool(issues_text) and issues_text.upper() != "NONE"

    if not approved or (has_issues and confidence < 7):
        print(f"❌ Reflection: confidence {confidence}/10")
        return {
            "reflection_ok":    False,
            "reflection_notes": f"Issues: {issues_text}. {notes}",
            "confidence_score": confidence,
            "error": f"Reflection failed ({confidence}/10): {issues_text}",
            "reflection_retries": state.get("reflection_retries", 0) + 1
        }

    print(f"✅ Reflection approved ({confidence}/10)")
    return {
        "reflection_ok":    True,
        "reflection_notes": notes,
        "confidence_score": confidence
    }

