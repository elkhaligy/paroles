"""Dependencies point inward: user_interface -> blocs -> application -> domain.

Services sit at the edge as well, and fulfil the interfaces in application.
"""
import ast
import unittest
from pathlib import Path

PACKAGE_FOLDER = Path(__file__).parent.parent / "paroles"
ALLOWED_LAYERS = {
    "domain": {"domain"},
    "application": {"application", "domain"},
    "services": {"services", "application", "domain"},
    "blocs": {"blocs", "application", "domain"},
    "user_interface": {"user_interface", "blocs", "domain"},
}
OUTSIDE_WORLD = {"gi", "urllib", "http", "socket", "json", "os", "pathlib", "subprocess",
                 "threading", "time", "sys"}


def imported_modules(file):
    for node in ast.walk(ast.parse(file.read_text())):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            yield node.module


class LayerTests(unittest.TestCase):
    def test_every_folder_has_a_rule(self):
        folders = {file.parent.name for file in PACKAGE_FOLDER.glob("*/__init__.py")}
        self.assertEqual(folders, set(ALLOWED_LAYERS))

    def test_imports_point_inward(self):
        for layer, allowed_layers in ALLOWED_LAYERS.items():
            for file in (PACKAGE_FOLDER / layer).rglob("*.py"):
                for module in imported_modules(file):
                    if module.startswith("paroles."):
                        self.assertIn(
                            module.split(".")[1], allowed_layers,
                            f"{file.relative_to(PACKAGE_FOLDER)} must not import {module}")

    def test_inner_layers_do_not_touch_the_outside_world(self):
        for layer in ("domain", "application", "blocs"):
            for file in (PACKAGE_FOLDER / layer).rglob("*.py"):
                for module in imported_modules(file):
                    self.assertNotIn(module.split(".")[0], OUTSIDE_WORLD,
                                     f"{file.relative_to(PACKAGE_FOLDER)} must not import {module}")

    def test_components_use_only_the_bloc_of_their_feature(self):
        """user_interface/lyrics/ may use blocs/lyrics/, but its components/ use no bloc."""
        user_interface_folder = PACKAGE_FOLDER / "user_interface"
        for file in user_interface_folder.rglob("*.py"):
            location = file.relative_to(user_interface_folder)
            is_bloc_owner = len(location.parts) == 2
            for module in imported_modules(file):
                if module.startswith("paroles.blocs"):
                    self.assertTrue(is_bloc_owner, f"{location} must not know about blocs")
                    self.assertTrue(module.startswith(f"paroles.blocs.{location.parts[0]}."),
                                    f"{location} must not import {module}")

    def test_features_do_not_know_each_other(self):
        user_interface_folder = PACKAGE_FOLDER / "user_interface"
        for file in user_interface_folder.glob("*/**/*.py"):
            location = file.relative_to(user_interface_folder)
            for module in imported_modules(file):
                if module.startswith("paroles.user_interface."):
                    self.assertTrue(
                        module.startswith(f"paroles.user_interface.{location.parts[0]}."),
                        f"{location} must not import {module}")

    def test_blocs_do_not_know_each_other(self):
        for file in (PACKAGE_FOLDER / "blocs").glob("*/*.py"):
            own_bloc = file.parent.name
            for module in imported_modules(file):
                if module.startswith("paroles.blocs.") and module != "paroles.blocs.bloc":
                    self.assertTrue(module.startswith(f"paroles.blocs.{own_bloc}."),
                                    f"{file.name} must not import {module}")
