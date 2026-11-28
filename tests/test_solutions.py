import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

import validate_solutions as vs
from tests import ROOT


def mutate(source: Path, target: Path, edit) -> Path:
    """Copy a package, letting `edit(name, data)` change or drop (return None) each entry."""
    with zipfile.ZipFile(source) as zin, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = edit(info.filename, zin.read(info))
            if data is not None:
                zout.writestr(info, data)
    return target


class StandalonePackageTests(unittest.TestCase):
    def test_every_shipped_package_is_standalone(self):
        packages, problems = vs.check_all(ROOT / "solutions")
        self.assertEqual(len(packages), 8)
        self.assertEqual(problems, [])

    def test_packages_share_no_component(self):
        packages, _ = vs.check_all(ROOT / "solutions")
        self.assertEqual(vs.check_isolation(packages), [])
        flows = [wid for p in packages for wid in p.workflows]
        refs = [name for p in packages for name in p.connection_refs]
        self.assertEqual(len(flows), len(set(flows)))
        self.assertEqual(len(refs), len(set(refs)))

    def test_isolation_check_detects_shared_components(self):
        shared = {"unique_name": "A", "app_name": "app", "workflows": {"w1": "Flow"},
                  "connection_refs": {"cr_x": "shared_sharepointonline"}}
        a = vs.Package("a.zip", **shared)
        b = vs.Package("b.zip", **shared)
        problems = vs.check_isolation([a, b])
        self.assertEqual(len(problems), 4)
        self.assertTrue(any("workflow w1" in p for p in problems))

    def test_missing_flow_file_is_detected(self):
        source = ROOT / "solutions" / "HRLetterSelfService_1_4_0_0.zip"
        with tempfile.TemporaryDirectory() as tmp:
            flow_file = "1FE33A7A-88DF-4BB7-AA01-317DA6D6AE7D.json"
            target = mutate(source, Path(tmp) / source.name,
                            lambda n, d: None if n.startswith("Workflows/") and n.endswith(flow_file) else d)
            pkg = vs.check_package(target)
        self.assertTrue(any("missing from the package" in p for p in pkg.problems), pkg.problems)

    def test_undefined_connection_reference_is_detected(self):
        source = ROOT / "solutions" / "HRLetterSelfService_1_4_0_0.zip"

        def rename_definition(name, data):
            if name == "customizations.xml":
                return data.decode("utf-8").replace('connectionreferencelogicalname="cr30a_hrletter_sharepointonline"',
                                                    'connectionreferencelogicalname="cr30a_other_sharepointonline"').encode("utf-8")
            return data

        with tempfile.TemporaryDirectory() as tmp:
            pkg = vs.check_package(mutate(source, Path(tmp) / source.name, rename_definition))
        joined = " | ".join(pkg.problems)
        self.assertIn("referenced but not defined", joined)
        self.assertIn("defined but never used", joined)

    def test_non_standard_connector_is_rejected(self):
        source = ROOT / "solutions" / "HRLetterSelfService_1_4_0_0.zip"

        def swap_connector(name, data):
            if name == "customizations.xml":
                text = data.decode("utf-8")
                return text.replace("shared_sharepointonline</connectorid>", "shared_sql</connectorid>").encode("utf-8")
            return data

        with tempfile.TemporaryDirectory() as tmp:
            pkg = vs.check_package(mutate(source, Path(tmp) / source.name, swap_connector))
        self.assertTrue(any("non-standard connector" in p for p in pkg.problems), pkg.problems)


class DeploymentSettingsTests(unittest.TestCase):
    def test_templates_are_current(self):
        script = str(ROOT / "scripts" / "generate_deployment_settings.py")
        result = subprocess.run([sys.executable, script, "--check"], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
