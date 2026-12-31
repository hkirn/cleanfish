"""Checks rules of the project that no other test would notice."""

import ast
import re
import unittest
import xml.etree.ElementTree as ET

from common import ROOT

APP = sorted((ROOT / "python/cleanfish").rglob("*.py"))


class RulesTest(unittest.TestCase):
    """See AGENTS.md, section 3."""

    def test_library_only_in_provider(self):
        """Only the Dreame provider imports dreame_client."""
        users = [p.name for p in APP if re.search(r"^\s*(import|from) dreame_client", p.read_text(), re.M)]
        self.assertEqual(users, ["dreame.py"])

    def test_documentation(self):
        """Every function describes itself and its parameters."""
        for path in APP:
            for node in ast.walk(ast.parse(path.read_text(), feature_version=(3, 11))):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    doc = ast.get_docstring(node) or ""
                    self.assertTrue(doc, f"{path.name}: {node.name}")
                    for arg in [*node.args.args, *node.args.kwonlyargs]:
                        if arg.arg != "self":
                            self.assertIn(f"{arg.arg}:", doc, f"{path.name}: {node.name}")

    def test_qml_knows_all_errors(self):
        """Every error code has a text in QML."""
        from cleanfish.core import errors

        qml = (ROOT / "qml/cleanfish.qml").read_text()
        for cls in vars(errors).values():
            if isinstance(cls, type):
                self.assertIn(f'case "{cls.code}":', qml)

    def test_qml_knows_all_names(self):
        """Every state, error, ... of the library has a text in QML."""
        from dreame_client import codes

        known = set(re.findall(r'case "(\w+)"', (ROOT / "qml/pages/Names.js").read_text()))
        for table in (codes.STATES, codes.ERRORS, codes.CHARGING, codes.SUCTION_LEVELS,
                      codes.STATION_STATES, codes.ROOM_TYPES):
            for name in table.values():
                self.assertTrue({name, re.sub(r"_[0-9]+$", "", name)} & known, name)

    def test_qml_knows_the_history(self):
        """Every result and every reason of an interruption has a text in QML."""
        from dreame_client import codes

        text = (ROOT / "qml/pages/Names.js").read_text()
        for function, table in (("cleaningResult", codes.CLEANING_RESULTS),
                                ("interruptReason", codes.INTERRUPT_REASONS)):
            body = text.split(f"function {function}(")[1].split("\n}\n")[0]
            self.assertLessEqual(set(table.values()), set(re.findall(r'case "(\w+)"', body)))

    def test_qml_knows_all_tasks(self):
        """Every task of the station has a button."""
        from cleanfish.core.models import STATION_TASKS

        qml = (ROOT / "qml/pages/MaintenancePage.qml").read_text()
        for task in STATION_TASKS:
            self.assertIn(f'"{task}"', qml)

    def test_german_is_complete(self):
        """Every text used in QML is translated, see tools/translations_de.py."""
        messages = list(ET.parse(ROOT / "translations/cleanfish-de.ts").iter("message"))
        for message in messages:
            self.assertTrue(message.findtext("translation"), message.findtext("source"))
        sources = {m.findtext("source") for m in messages}
        for path in (ROOT / "qml").rglob("*.*"):
            for call in re.findall(r'qsTr\(((?:"[^"]*"[\s+]*)+)\)', path.read_text()):
                self.assertIn("".join(re.findall(r'"([^"]*)"', call)), sources, path.name)

    def test_versions(self):
        """App and package have the same version."""
        import cleanfish

        spec = (ROOT / "rpm/cleanfish.spec").read_text()
        self.assertIn(f"Version:    {cleanfish.__version__}\n", spec)

    def test_own_license_in_app_folder(self):
        """The license of the app is packaged where Sailjail lets the app read it."""
        from cleanfish import licenses

        self.assertEqual(licenses._OWN, ROOT / "LICENSE")
        self.assertTrue(licenses.all_licenses()[0]["text"])
        spec = (ROOT / "rpm/cleanfish.spec").read_text()
        self.assertIn("%{buildroot}%{_datadir}/%{name}/LICENSE\n", spec)


if __name__ == "__main__":
    unittest.main()
