# node_explainer.py — Node 13: Documentation Explainer

from state import State


def explainer(state: State):
    """Passthrough node for final explanation and documentation delivery."""
    explanation = state.get("explanation")
    if not explanation:
        return {"explanation": "Code completed successfully. See final code above."}
    return {"explanation": explanation}

