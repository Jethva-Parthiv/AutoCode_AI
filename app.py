# app.py — Streamlit UI for Autonomous Python Coding Agent

import os
import sys
import streamlit as st

st.set_page_config(
    page_title="Autonomous Python Coding Agent",
    page_icon="🤖",
    layout="wide"
)

# ── STYLING ───────────────────────────────────────────────────────
st.markdown("""
<style>
    .node-card {
        border-radius: 10px;
        padding: 12px 16px;
        margin: 6px 0;
        border-left: 4px solid #444;
        font-size: 14px;
        background: #1e2130;
    }
    .node-pass { border-left-color: #00cc88; }
    .node-fail { border-left-color: #ff4444; }
    .node-skip { border-left-color: #888888; }
    .title-grad {
        background: linear-gradient(90deg, #00cc88, #0088ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.2rem;
        font-weight: 800;
    }
</style>
""", unsafe_allow_html=True)

# ── HEADER ────────────────────────────────────────────────────────
st.markdown('<p class="title-grad">🤖 Autonomous Python Coding Agent</p>', unsafe_allow_html=True)
st.markdown("**Core 5-Node LangGraph Pipeline** · Autonomous Planning · Code Generation · Subprocess Execution · Self-Healing Debugger")
st.divider()

# ── SIDEBAR ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Pipeline Nodes")
    st.markdown("""
1. 📋 **Planner** — Breaks task into technical specifications
2. 💻 **Coder** — Generates typed Python code
3. 🧪 **Tester** — Runs code in isolated subprocess
4. 🔧 **Debugger** — Self-heals errors with feedback loop
5. 📖 **Explainer** — Delivers documented solution
    """)
    st.divider()
    st.markdown("### 💡 Core Capabilities")
    st.markdown("""
- **Autonomous Error Recovery**: Code failures automatically trigger diagnosis and patching (up to 3 retries).
- **Subprocess Isolation**: Runs code in a sandboxed subprocess to detect runtime errors.
- **Explainability**: Code is accompanied by algorithm design and complexity notes.
    """)
    st.divider()
    st.markdown("Built with `LangGraph` · `Groq` · `Streamlit`")


# ── HELPERS ───────────────────────────────────────────────────────
def node_card(icon: str, name: str, status: str, detail: str = ""):
    cls = {"pass": "node-pass", "fail": "node-fail", "skip": "node-skip"}.get(status, "node-skip")
    emoji = {"pass": "✅", "fail": "❌", "skip": "⏭️"}.get(status, "⏳")
    detail_html = f"<span style='color:#888;font-size:12px'> — {detail}</span>" if detail else ""
    st.markdown(
        f'<div class="node-card {cls}">{emoji} <b>{icon} {name}</b>{detail_html}</div>',
        unsafe_allow_html=True
    )


def initial_state(task_text: str):
    return {
        "task":        task_text,
        "plan":        "",
        "code":        "",
        "test_result": "",
        "error":       "",
        "fixed_code":  "",
        "final_code":  "",
        "explanation": "",
        "retries":     0,
        "passed":      False,
    }


# ── EXAMPLES ──────────────────────────────────────────────────────
examples = [
    "Write a Python function to find all prime numbers up to n",
    "Write a Python function to check if a string is a palindrome",
    "Write a Python function to find the second largest number in a list",
    "Write a Python function to flatten a nested list of arbitrary depth",
    "Write a Python function to compute the Fibonacci sequence up to n terms",
]

def set_example_task(example_text):
    st.session_state["task_input"] = example_text


# ── INPUT SECTION ─────────────────────────────────────────────────
col1, col2 = st.columns([3, 1])

with col1:
    task = st.text_area(
        "🎯 Enter your Python task:",
        placeholder="e.g. Write a Python function to check if a string is a palindrome",
        height=110,
        key="task_input"
    )

with col2:
    st.markdown("**💡 Try an example:**")
    for ex in examples:
        st.button(
            ex[:36] + "…",
            key=ex,
            use_container_width=True,
            on_click=set_example_task,
            args=(ex,)
        )

run_btn = st.button("▶ Run Agent", type="primary", use_container_width=True, disabled=not bool(task))

# ── PIPELINE EXECUTION ────────────────────────────────────────────
if run_btn and task:
    st.divider()
    st.markdown("### 🔄 Pipeline Execution")

    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from graph import graph
    except Exception as e:
        st.error(f"❌ Failed to load agent graph: {e}")
        st.stop()

    col_status, col_task = st.columns([1, 2])
    with col_status:
        st.markdown("#### 📊 Node Status")
    with col_task:
        st.markdown("#### 💬 Active Task")
        st.info(task)

    with st.spinner("🤖 Agent is designing, testing, and verifying code (~10-25 seconds)..."):
        try:
            result = graph.invoke(initial_state(task), {"recursion_limit": 25})
            success = True
        except Exception as e:
            st.error(f"❌ Agent execution error: {e}")
            success = False
            result = {}

    if success and result:
        final_code = result.get("final_code") or result.get("code", "")
        passed     = result.get("passed", False)
        retries    = result.get("retries", 0)

        # Render Node Cards
        with col_status:
            node_card("📋", "Planner",   "pass", "Blueprint generated")
            node_card("💻", "Coder",     "pass", f"{len(final_code.splitlines())} lines written")
            node_card("🧪", "Tester",    "pass" if passed else "fail", "Passed execution" if passed else f"Failed ({retries} retries)")
            if retries > 0:
                node_card("🔧", "Debugger",  "pass" if passed else "fail", f"Attempted {retries} fix(es)")
            else:
                node_card("🔧", "Debugger",  "skip", "No bugs encountered")
            node_card("📖", "Explainer", "pass", "Documentation ready")

        # Summary Metrics
        st.divider()
        st.markdown("### 📈 Execution Summary")
        m1, m2, m3 = st.columns(3)
        m1.metric("Execution Status", "✅ Success" if passed else "❌ Incomplete")
        m2.metric("Self-Healing Retries", f"{retries} / 3")
        m3.metric("Code Size", f"{len(final_code.splitlines())} lines")

        # Final Code
        st.divider()
        st.markdown("### 💻 Final Code")
        st.code(final_code, language="python")

        # Expanders
        with st.expander("📋 View Architecture Plan"):
            st.markdown(result.get("plan", "No plan recorded."))

        with st.expander("🧪 View Test Output"):
            test_out = result.get("test_result", "")
            if test_out:
                st.code(test_out, language="text")
            else:
                st.info("No terminal stdout was captured.")

        # Explanation
        st.divider()
        st.markdown("### 📖 Explanation & Documentation")
        explanation = result.get("explanation", "")
        if explanation:
            st.markdown(explanation)
        else:
            st.info("See the final code above.")

        if passed:
            st.success("✅ Agent pipeline finished successfully!")
        else:
            st.warning("⚠️ Code completed with warnings or hit retry limit.")

elif run_btn and not task:
    st.warning("⚠️ Please provide a task description first.")

# ── FOOTER ────────────────────────────────────────────────────────
st.divider()
st.markdown(
    "<center style='color:#666;font-size:13px'>"
    "Autonomous Python Coding Agent &nbsp;·&nbsp; Powered by LangGraph & Groq"
    "</center>",
    unsafe_allow_html=True
)
