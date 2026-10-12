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
    .node-skip { border-left-color: #ffaa00; }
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
st.markdown("**Autonomous LangGraph Pipeline** · AST Validation · Property-Based Fuzzing (`hypothesis`) · Latency Benchmarking · Self-Healing Debugger")
st.divider()

# ── SIDEBAR ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Pipeline Nodes")
    st.markdown("""
1. 📋 **Planner** — Technical specification blueprint
2. 💻 **Coder** — Generates typed code (queries ChromaDB)
3. 🌳 **AST Validator** — Pre-run syntax & import verification
4. 🧬 **Test Generator** — Creates assert-based unit tests
5. 🧪 **Tester** — Runs code & test suite in subprocess
6. 🎲 **Hypothesis** — Property-based randomized fuzzing
7. ⚡ **Benchmarker** — Profiles execution latency across 1k runs
8. 🔧 **Debugger** — Self-heals & stores fixes in ChromaDB
9. 📖 **Explainer** — Delivers documented solution
    """)
    st.divider()
    st.markdown("### 🧠 Key Capabilities")
    st.markdown("""
- **AST Pre-Validation**: Intercepts syntax bugs and hallucinated imports before runtime.
- **Auto-Generated Tests**: Generates dedicated assertion suites covering edge cases.
- **Property-Based Fuzzing**: Uses `hypothesis` to test hundreds of randomized inputs.
- **Latency Profiling**: Profiles execution times with `timeit` to catch performance bottlenecks.
- **Persistent Bug Memory**: ChromaDB stores `(error, fix)` patterns to prevent repeating mistakes.
    """)
    st.divider()
    st.markdown("Built with `LangGraph` · `Groq` · `Hypothesis` · `ChromaDB` · `Streamlit`")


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
        "task":              task_text,
        "plan":              "",
        "code":              "",
        "test_result":       "",
        "error":             "",
        "fixed_code":        "",
        "final_code":        "",
        "explanation":       "",
        "retries":           0,
        "passed":            False,
        "ast_valid":         False,
        "generated_tests":   "",
        "hypothesis_result": "",
        "benchmark_ms":      0.0,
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

    with st.spinner("🤖 Agent is planning, testing, fuzzing with Hypothesis, and benchmarking..."):
        try:
            result = graph.invoke(initial_state(task), {"recursion_limit": 35})
            success = True
        except Exception as e:
            st.error(f"❌ Agent execution error: {e}")
            success = False
            result = {}

    if success and result:
        final_code = result.get("final_code") or result.get("code", "")
        passed     = result.get("passed", False)
        ast_ok     = result.get("ast_valid", False)
        tests      = result.get("generated_tests", "")
        hyp        = result.get("hypothesis_result", "")
        bms        = result.get("benchmark_ms", 0.0)
        retries    = result.get("retries", 0)

        hyp_status = "pass" if "✅" in hyp else ("skip" if "⚠️" in hyp else "skip")

        # Render Node Cards
        with col_status:
            node_card("📋", "Planner",        "pass", "Blueprint generated")
            node_card("💻", "Coder",          "pass", f"{len(final_code.splitlines())} lines written")
            node_card("🌳", "AST Validator",  "pass" if ast_ok else "fail", "Syntax & imports valid" if ast_ok else "Syntax error")
            node_card("🧬", "Test Generator", "pass" if tests else "skip", f"{tests.count('def test_')} unit tests created")
            node_card("🧪", "Tester",         "pass" if passed else "fail", "Unit tests passed" if passed else f"Failed ({retries} retries)")
            node_card("🎲", "Hypothesis",     hyp_status, hyp[:35] if hyp else "Skipped")
            node_card("⚡", "Benchmarker",    "pass" if bms > 0 else "skip", f"{bms:.2f}ms / 1k runs" if bms > 0 else "Skipped")
            if retries > 0:
                node_card("🔧", "Debugger",   "pass" if passed else "fail", f"Attempted {retries} fix(es)")
            else:
                node_card("🔧", "Debugger",   "skip", "No bugs encountered")
            node_card("📖", "Explainer",      "pass", "Documentation ready")

        # Summary Metrics
        st.divider()
        st.markdown("### 📈 Execution Summary")
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Execution", "✅ Success" if passed else "❌ Incomplete")
        m2.metric("AST Syntax", "✅ Valid" if ast_ok else "❌ Failed")
        m3.metric("Latency (1k runs)", f"{bms:.2f}ms" if bms > 0 else "N/A")
        m4.metric("Fuzz Testing", "✅ Passed" if "✅" in hyp else ("⚠️ Edge Found" if "⚠️" in hyp else "Skipped"))
        m5.metric("Debug Retries", f"{retries} / 3")

        # Final Code
        st.divider()
        st.markdown("### 💻 Final Code")
        st.code(final_code, language="python")

        # Expanders
        with st.expander("📋 View Architecture Plan"):
            st.markdown(result.get("plan", "No plan recorded."))

        with st.expander("🧬 View Generated Test Suite"):
            if tests:
                st.code(tests, language="python")
            else:
                st.info("No generated tests captured.")

        with st.expander("🧪 View Test Output"):
            test_out = result.get("test_result", "")
            if test_out:
                st.code(test_out, language="text")
            else:
                st.info("No terminal stdout was captured.")

        with st.expander("🎲 View Hypothesis Fuzzing Results"):
            if "✅" in hyp:
                st.success(hyp)
            elif "⚠️" in hyp:
                st.warning(hyp)
            else:
                st.info("Hypothesis fuzzing skipped or not applicable.")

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
    "Autonomous Python Coding Agent &nbsp;·&nbsp; Powered by LangGraph, Groq, ChromaDB & Hypothesis"
    "</center>",
    unsafe_allow_html=True
)
