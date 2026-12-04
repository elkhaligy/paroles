"""Keeps dependencies pointing one way: ui and services may use core, never the reverse."""
import ast
import unittest
from pathlib import Path

PACKAGE = Path(__file__).parent.parent / "paroles"
FORBIDDEN = {
    "core": ("gi", "urllib", "paroles.services", "paroles.ui", "paroles.app"),
    "services": ("paroles.ui", "paroles.app"),
    "ui": ("paroles.services", "paroles.app"),
}


def imports(path):
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            yield node.module or ""


class LayerTests(unittest.TestCase):
    def test_dependencies(self):
        for layer, banned in FORBIDDEN.items():
            for path in (PACKAGE / layer).glob("*.py"):
                for name in imports(path):
                    bad = any(name == b or name.startswith(b + ".") for b in banned)
                    self.assertFalse(bad, f"{layer}/{path.name} must not import {name}")
