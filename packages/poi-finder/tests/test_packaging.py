"""Regression checks for PyInstaller hidden imports in both build definitions."""

import ast
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
REQUIRED_HIDDEN_IMPORTS = {"poi_core", "PIL.ImageTk", "PIL._tkinter_finder"}


def _spec_hidden_imports() -> set[str]:
    tree = ast.parse((REPO_ROOT / "POIFinder.spec").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "Analysis"
        ):
            for keyword in node.keywords:
                if keyword.arg == "hiddenimports":
                    return set(ast.literal_eval(keyword.value))
    raise AssertionError("POIFinder.spec has no Analysis(hiddenimports=...)")


def _build_script_hidden_imports() -> set[str]:
    text = (REPO_ROOT / "build.ps1").read_text(encoding="utf-8")
    return set(re.findall(r"--hidden-import\s+([A-Za-z_][\w.]*)", text))


def test_both_build_definitions_bundle_pillow_tk_bridge():
    spec_imports = _spec_hidden_imports()
    script_imports = _build_script_hidden_imports()

    assert REQUIRED_HIDDEN_IMPORTS <= spec_imports
    assert REQUIRED_HIDDEN_IMPORTS <= script_imports
    assert spec_imports == script_imports
