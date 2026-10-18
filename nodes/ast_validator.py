# node_ast_validator.py — Node 3: AST Syntax & Import Validator

import ast
import importlib.util
from state import State


def ast_validator(state: State):
    """Parses Abstract Syntax Tree to catch syntax errors and hallucinated imports before runtime."""
    print("\n🌳 AST Validator checking syntax...")
    code = state["fixed_code"] if state.get("fixed_code") else state["code"]

    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        print(f"❌ Syntax error: {e}")
        return {"ast_valid": False, "error": f"SyntaxError at line {e.lineno}: {e.msg}"}

    # Hard-fail on hallucinated/unavailable imports
    hallucinated_imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                base = alias.name.split(".")[0]
                try:
                    found = importlib.util.find_spec(base) is not None
                except (ImportError, ValueError, ModuleNotFoundError):
                    found = False
                if not found:
                    hallucinated_imports.append(base)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                base = node.module.split(".")[0]
                try:
                    found = importlib.util.find_spec(base) is not None
                except (ImportError, ValueError, ModuleNotFoundError):
                    found = False
                if not found:
                    hallucinated_imports.append(base)

    if hallucinated_imports:
        unknown = list(set(hallucinated_imports))
        print(f"❌ Hallucinated/unavailable imports: {unknown}")
        return {
            "ast_valid": False,
            "error": f"Unknown or unavailable imports: {unknown}. "
                     f"Rewrite using only the Python standard library or already-imported packages."
        }

    # Soft warning on missing return hints
    missing = [n.name for n in ast.walk(tree)
               if isinstance(n, ast.FunctionDef) and not n.returns and n.name != "__init__"]
    if missing:
        print(f"⚠️ Missing return hints: {missing}")

    print("✅ AST passed!")
    return {"ast_valid": True}

