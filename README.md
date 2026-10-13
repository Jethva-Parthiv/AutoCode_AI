# 🤖 Autonomous Python Coding Agent

> An end-to-end autonomous, self-healing Python software engineering agent built using **LangGraph**, **Groq** (`openai/gpt-oss-120b`), **ChromaDB**, **Hypothesis**, and **Streamlit**.

---

## 🌟 Overview

Writing production-grade code with single-prompt LLM generation often results in subtle runtime errors, security vulnerabilities, hidden corner cases, or excessive algorithmic complexity.

This project coordinates **13 specialized agents** organized as a state machine in LangGraph. The agent plans, writes, validates syntax via AST, generates unit tests, executes code in a sandboxed subprocess, performs property-based fuzz testing, profiles execution speed, audits for security flaws, judges complexity, self-critiques via reflection, and refines the code until it produces documented, production-ready Python code.

---

## 🏗️ Architecture (13-Node Graph)

```
               [ User Task ]
                     │
                     ▼
             1. 📋 Planner
                     │
                     ▼
             2. 💻 Coder  ◄───────────────┐ (Feedback loop)
                     │                    │
                     ▼                    │
             3. 🌳 AST Validator ─(Fail)──► 8. 🔧 Debugger
                     │ (Pass)             │      │
                     ▼                    │      │ (Store fix in ChromaDB
             4. 🧬 Test Generator         │      │  & re-validate AST)
                     │                    │      ▼
                     ▼                    │
             5. 🧪 Tester ────────(Fail)──┘
                     │ (Pass)
                     ▼
             6. 🎲 Hypothesis (Property-based tests)
                     │
                     ▼
             7. ⚡ Benchmarker (Latency profiling)
                     │
                     ▼
             9. 🔒 Security Auditor ───(Fail)───┐
                     │ (Pass)                   │
                     ▼                          │
            10. 📊 Complexity Judge ───(Fail)───┼─► Re-route
                     │ (Pass)                   │   to Coder
                     ▼                          │
            11. 🪞 Self Reflection ────(Fail)───┘
                     │ (Approved)
                     ▼
            12. ✨ Reviewer (Polishing & type hints)
                     │
                     ▼
            13. 📖 Explainer (Final documentation)
                     │
                     ▼
               [ Final Output ]
```

---

## 🔍 The 13 Pipeline Nodes

### Phase 1: Planning & Implementation
1. **📋 Planner**: Analyzes task requirements, defines inputs/outputs, edge cases, and architectural steps.
2. **💻 Coder**: Writes type-hinted Python code with docstrings, querying ChromaDB vector memory for past bug fixes.

### Phase 2: Static Validation & Self-Healing
3. **🌳 AST Validator**: Inspects the code’s Abstract Syntax Tree to catch syntax errors and hallucinated/missing imports *before* running.
4. **🧬 Test Generator**: Autonomously writes assert-based unit tests covering normal cases, edge cases, and boundary inputs.
5. **🧪 Tester**: Executes code and unit tests in an isolated subprocess.
6. **🔧 Debugger**: Diagnoses traceback errors, applies targeted patches, and indexes `(error, fix)` pairs into ChromaDB vector memory.

### Phase 3: Deep Verification & Quality Gates
7. **🎲 Hypothesis**: Runs property-based fuzz tests with randomized inputs to catch unexpected crashes or boundary regressions.
8. **⚡ Benchmarker**: Profiles function execution time across 1,000 iterations using `timeit` to detect performance bottlenecks.
9. **🔒 Security Auditor**: Scans against security hazards such as `eval()`, `exec()`, `os.system()`, dynamic imports, or hardcoded secrets.
10. **📊 Complexity Judge**: Enforces line limits, indentation limits, and rates algorithmic complexity (1-10) to avoid over-engineering.

### Phase 4: Critique & Delivery
11. **🪞 Self Reflection**: A senior engineer critique evaluating confidence (1-10) and approving or requesting refinements.
12. **✨ Reviewer**: Polishes code formatting, docstrings, and type hints.
13. **📖 Explainer**: Formats the final solution and delivers an explanation covering approach, complexity, and usage.

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+
- A [Groq API Key](https://console.groq.com)

### 2. Setup Virtual Environment
```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root:
```env
GROQ_API_KEY=your_groq_api_key_here
```

---

## 💻 Usage

### Option A: Streamlit Web UI (Recommended)
Launch the interactive web application:
```bash
streamlit run app.py
```

### Option B: Terminal CLI
Execute the agent directly from the command line:
```bash
python graph.py
```

---

## 📁 Repository Structure
```
├── app.py            # Streamlit interactive web dashboard
├── graph.py          # LangGraph graph builder and orchestration
├── nodes.py          # Implementations of all 13 agent nodes & ChromaDB memory
├── edges.py          # Conditional routing logic & retry counters
├── state.py          # TypedDict schema defining graph state
├── requirements.txt  # Project dependencies
└── README.md         # Project documentation
```
