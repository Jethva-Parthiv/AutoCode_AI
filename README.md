# 🤖 Autonomous Python Coding Agent

> An end-to-end autonomous, self-healing Python software engineering agent built using **LangGraph**, **Portkey** (`ChatOpenAI` gateway), **ChromaDB**, **Hypothesis**, and **Streamlit**.

---

## 🌟 Overview

Writing production-grade code with single-prompt LLM generation often results in subtle runtime errors, security vulnerabilities, hidden corner cases, or excessive algorithmic complexity.

This project coordinates **13 specialized agents** organized as a state machine in LangGraph. The agent plans, writes, validates syntax via AST, generates unit tests, executes code in a sandboxed subprocess, performs property-based fuzz testing, profiles execution speed, audits for security flaws, judges complexity, self-critiques via reflection, and refines the code until it produces documented, production-ready Python code.

---

## 🏗️ Architecture (13-Node Graph)

```mermaid
flowchart TD
    Start([User Task]) --> Planner["1. 📋 Planner"]
    Planner --> Coder["2. 💻 Coder"]

    subgraph Phase1 ["Phase 1: Code Synthesis & Static Check"]
        Coder --> AST{"3. 🌳 AST Validator"}
        AST -- "Valid" --> TestGen["4. 🧬 Test Generator"]
        AST -- "Syntax / Import Error" --> Debugger["8. 🔧 Debugger"]
    end

    subgraph Phase2 ["Phase 2: Execution & Self-Healing"]
        TestGen --> Tester{"5. 🧪 Tester"}
        Tester -- "Tests Failed" --> Debugger
        Debugger -- "Re-validate Patch" --> AST
        Tester -- "Tests Passed" --> Hypothesis["6. 🎲 Hypothesis Tester"]
    end

    subgraph Phase3 ["Phase 3: Fuzzing & Benchmarking"]
        Hypothesis --> Benchmark{"7. ⚡ Benchmarker"}
        Benchmark -- "Too Slow" --> Debugger
        Benchmark -- "Pass" --> Security{"9. 🔒 Security Auditor"}
    end

    subgraph Phase4 ["Phase 4: Governance & Delivery"]
        Security -- "Security Risk" --> Coder
        Security -- "Pass" --> Complexity{"10. 📊 Complexity Judge"}
        Complexity -- "Too Complex" --> Coder
        Complexity -- "Pass" --> Reflection{"11. 🪞 Self Reflection"}
        Reflection -- "Needs Revision" --> Coder
        Reflection -- "Approved" --> Reviewer["12. ✨ Reviewer"]
        Reviewer --> Explainer["13. 📖 Explainer"]
    end

    Explainer --> EndNode([Verified Python Output])

    subgraph Memory ["Vector Memory"]
        Chroma[("🧠 ChromaDB (bug_fixes)")]
    end
    Debugger -. "Save (Error, Fix)" .-> Chroma
    Chroma -. "Retrieve Past Fixes" .-> Coder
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
- A [Portkey API Key](https://app.portkey.ai) and optional Virtual Key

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
PORTKEY_API_KEY=your_portkey_api_key_here
PORTKEY_VIRTUAL_KEY=your_portkey_virtual_key_here
PORTKEY_MODEL=gpt-4o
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
├── app.py                  # Streamlit interactive web dashboard
├── graph.py                # LangGraph graph builder and orchestration
├── edges.py                # Conditional routing logic & retry counters
├── state.py                # TypedDict schema defining graph state
├── config.py               # Shared LLM & ChromaDB configuration
│
├── nodes/                  # Package containing all 13 specialized pipeline nodes
│   ├── __init__.py         # Package exports
│   ├── planner.py          # Node 1: Task decomposition & planning
│   ├── coder.py            # Node 2: Code synthesis & memory recall
│   ├── ast_validator.py    # Node 3: Static syntax & import validation
│   ├── test_generator.py   # Node 4: Assert-based test suite synthesis
│   ├── tester.py           # Node 5: Subprocess execution sandbox
│   ├── hypothesis.py       # Node 6: Property-based fuzz testing
│   ├── benchmark.py        # Node 7: Latency profiling (1k runs via timeit)
│   ├── debugger.py         # Node 8: Self-healing bug repair & memory storage
│   ├── security.py         # Node 9: Static vulnerability & secret auditing
│   ├── complexity.py       # Node 10: Complexity scoring & nesting guard
│   ├── reflection.py       # Node 11: Senior engineer critique (1-10)
│   ├── reviewer.py         # Node 12: Code polishing & docstrings
│   └── explainer.py        # Node 13: Final documentation delivery
│
├── requirements.txt        # Project dependencies
└── README.md               # Project documentation
```
