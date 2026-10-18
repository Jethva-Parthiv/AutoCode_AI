# node_benchmark.py — Node 7: Performance Benchmarker

import os
import sys
import ast
import re
import subprocess
import tempfile
from state import State


def performance_benchmarker(state: State):
    """Profiles execution time across 1,000 iterations using timeit."""
    print("\n⚡ Benchmarking performance...")
    code = state["fixed_code"] if state.get("fixed_code") else state["code"]

    try:
        tree = ast.parse(code)
        fn_names = [n.name for n in ast.walk(tree)
                    if isinstance(n, ast.FunctionDef) and not n.name.startswith("_")]
    except SyntaxError:
        fn_names = []

    if not fn_names:
        print("⚡ No benchmarkable function found — skipped")
        return {"benchmark_ms": 0.0}

    fn_name = fn_names[0]
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".py", delete=False, encoding="utf-8"
        ) as tmp:
            tmp.write(code)
            tmp.write("\n\n")
            tmp.write(
                "import timeit as _t\n"
                f"_f = {fn_name}\n"
                "_ran = False\n"
                "for _call in [lambda: _f(100), lambda: _f('hello'), "
                "lambda: _f([1,2,3,4,5]), lambda: _f('racecar'), lambda: _f(10)]:\n"
                "    try:\n"
                "        _ms = _t.timeit(_call, number=1000) * 1000\n"
                "        print('BENCHMARK:' + str(round(_ms, 2)) + 'ms')\n"
                "        _ran = True\n"
                "        break\n"
                "    except Exception:\n"
                "        continue\n"
                "if not _ran:\n"
                "    print('BENCHMARK:skipped')\n"
            )
            tmp_path = tmp.name

        result = subprocess.run(
            [sys.executable, tmp_path],
            capture_output=True, text=True, timeout=20
        )
        output = result.stdout + result.stderr
        match  = re.search(r"BENCHMARK:([\d.]+)ms", output)
        if match:
            ms = float(match.group(1))
            print(f"⚡ {ms:.2f}ms per 1000 runs")
            if ms > 5000:
                return {
                    "benchmark_ms": ms,
                    "error": f"Too slow: {ms:.0f}ms. Optimize algorithm.",
                    "passed": False
                }
            return {"benchmark_ms": ms}
        return {"benchmark_ms": 0.0}
    except Exception as e:
        print(f"⚠️ Benchmark error: {e}")
        return {"benchmark_ms": 0.0}
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)

