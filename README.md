# 🤖 Autonomous Python Coding Agent

> An autonomous, self-healing Python coding agent built using **LangGraph**, **Groq** (`openai/gpt-oss-120b`), **ChromaDB**, **Hypothesis**, and **Streamlit**.

---

## 🌟 Overview

Writing code with a single LLM prompt often produces subtle syntax issues, unhandled corner cases, or slow algorithmic bottlenecks.

This project coordinates specialized nodes in a **LangGraph state machine** to plan, write, statically validate, auto-generate unit tests, fuzz-test with randomized inputs, profile execution latency, and explain Python code autonomously.

---

## 🏗️ Architecture

```
               ┌────────────────┐
               │  1. 📋 Planner │
               └───────┬────────┘
                       │
                       ▼
               ┌────────────────┐
        ┌─────►│  2. 💻 Coder   │
        │      └───────┬────────┘
        │              │
        │              ▼
        │      ┌────────────────┐           (Fail)
        │      │3. 🌳 AST Check ├───────────────────────┐
        │      └───────┬────────┘                       │
        │              │ (Pass)                         │
        │              ▼                                │
        │      ┌────────────────┐                       │
        │      │4. 🧬 Test Gen  │                       │
        │      └───────┬────────┘                       │
        │              │                                │
        │              ▼                                │
        │      ┌────────────────┐           (Fail)      │
        │      │  5. 🧪 Tester  ├───────────────────────┤
        │      └───────┬────────┘                       │
        │              │ (Pass)                         │
        │              ▼                                │
        │      ┌────────────────┐                       │
        │      │ 6. 🎲 Hypoth.  │                       │
        │      └───────┬────────┘                       │
        │              │                                │
        │              ▼                                │
        │      ┌────────────────┐ (Too Slow)            │
        │      │ 7. ⚡ Benchmark├───────────────────────┤
        │      └───────┬────────┘                       │
        │              │ (Pass)                         ▼
        │              │                        ┌───────────────┐
        │              │                        │ 8. 🔧 Debugger│
        │              │                        └───────┬───────┘
        │              │                                │ (Store fix in ChromaDB
        │              │                                │  & loop to AST Check)
        │              │◄───────────────────────────────┘
        │              │
        │              ▼
        │      ┌────────────────┐
        └──────┤ 9. 📖 Explainer│
               └───────┬────────┘
                       │
                       ▼
                    [ END ]
```

### Pipeline Nodes:
1. **📋 Planner**: Analyzes task requirements, defines inputs/outputs, edge cases, and architectural steps.
2. **💻 Coder**: Implements type-hinted, documented Python code, referencing ChromaDB memory for past fixes.
3. **🌳 AST Validator**: Parses abstract syntax trees to detect syntax errors and hallucinated imports before code is run.
4. **🧬 Test Generator**: Autonomously writes comprehensive assertion suites covering normal cases, edge cases, and boundaries.
5. **🧪 Tester**: Executes code and unit tests in an isolated subprocess.
6. **🎲 Hypothesis**: Runs property-based fuzz testing with randomized inputs to detect unexpected crashes or boundary regressions.
7. **⚡ Benchmarker**: Profiles execution latency across 1,000 iterations using `timeit` to detect performance bottlenecks.
8. **🔧 Debugger**: Diagnoses traceback errors, applies targeted patches, and indexes bug-fix pairs into ChromaDB.
9. **📖 Explainer**: Formats final outputs and explains algorithmic complexity and performance characteristics.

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

### Option A: Streamlit Web UI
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
├── nodes.py          # Implementations of agent nodes & ChromaDB memory
├── edges.py          # Conditional routing logic (AST, tests, benchmarks)
├── state.py          # TypedDict schema defining graph state
├── requirements.txt  # Project dependencies (ChromaDB & Hypothesis)
└── README.md         # Project documentation
```
