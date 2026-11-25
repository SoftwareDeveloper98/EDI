import subprocess
import sys
import unittest

import modernize
import retheme
from tests import ROOT


class SourceConformanceTests(unittest.TestCase):
    """The checked-in sources must already satisfy every automated standard."""

    def test_colours_and_fonts_match_the_design_tokens(self):
        for path in (ROOT / "src").rglob("*.yaml"):
            text = path.read_text(encoding="utf-8")
            rtl = any("ArabicEdition" in part for part in path.parts)
            self.assertEqual(retheme.convert(text, rtl=rtl), text, str(path.relative_to(ROOT)))

    def test_interaction_and_accessibility_standards_are_applied(self):
        for path in (ROOT / "src").rglob("*.yaml"):
            if path.name.startswith("_EditorState"):
                continue
            text = path.read_text(encoding="utf-8")
            legacy = path.name.endswith(".fx.yaml")
            self.assertEqual(modernize.rewrite_yaml(text, legacy), text, str(path.relative_to(ROOT)))

    def test_validate_repo_passes(self):
        script = str(ROOT / "scripts" / "validate_repo.py")
        result = subprocess.run([sys.executable, script], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
