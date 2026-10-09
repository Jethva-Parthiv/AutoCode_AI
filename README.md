# 🤖 Autonomous Python Coding Agent

> An autonomous, self-healing Python coding agent built using **LangGraph**, **Groq** (`openai/gpt-oss-120b`), and **Streamlit**.

---

## 🌟 Overview

Writing code with a single LLM prompt often produces subtle syntax issues or runtime exceptions that require manual human correction.

This project uses a **multi-agent state machine** built on LangGraph to coordinate specialized nodes that plan, write, test, diagnose, and explain Python code autonomously. If execution fails, the agent self-heals by routing errors directly to a dedicated debugging node.

---

## 🏗️ Architecture

```
        ┌────────────────┐
        │  1. 📋 Planner │
        └───────┬────────┘
                │
                ▼
        ┌────────────────┐
        │  2. 💻 Coder   │
        └───────┬────────┘
                │
                ▼
        ┌────────────────┐           (Fail & Retries < 3)
        │  3. 🧪 Tester  ├───────────────────────────────┐
        └───────┬────────┘                               │
                │                                        ▼
                │ (Pass or Retries >= 3)         ┌───────────────┐
                │                                │ 4. 🔧 Debugger│
                ▼                                └───────┬───────┘
        ┌────────────────┐                               │
        │ 5. 📖 Explainer│◄──────────────────────────────┘
        └───────┬────────┘          (Loop back to Tester)
                │
                ▼
             [ END ]
```

### Pipeline Nodes:
1. **📋 Planner**: Analyzes task requirements, defines inputs/outputs, edge cases, and architectural steps.
2. **💻 Coder**: Implements type-hinted, documented Python code according to the blueprint.
3. **🧪 Tester**: Executes code inside an isolated subprocess and validates runtime exit codes and stdout.
4. **🔧 Debugger**: Diagnoses traceback errors, applies targeted patches, and loops back to the tester (up to 3 retries).
5. **📖 Explainer**: Reviews working code, formats final outputs, and explains algorithmic complexity and usage.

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
├── nodes.py          # Implementations of agent nodes
├── edges.py          # Conditional routing logic for test evaluation
├── state.py          # TypedDict schema defining graph state
├── requirements.txt  # Project dependencies
└── README.md         # Project documentation
```
