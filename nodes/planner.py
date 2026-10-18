# node_planner.py — Node 1: Task Planner

from langchain_core.messages import HumanMessage, SystemMessage
from config import llm
from state import State


def planner(state: State):
    """Breaks down the coding task into clear technical specifications and steps."""
    print("\n📋 Planner thinking...")
    response = llm.invoke([
        SystemMessage(content="You are a coding planner. Break tasks into clear steps."),
        HumanMessage(content=f"""
Break this coding task into clear steps:
Task: {state['task']}
Reply with:
1. What the function should do
2. Input and output format
3. Edge cases to handle
4. Test cases to verify
""")
    ])
    print("Plan ready")
    return {"plan": response.content}

