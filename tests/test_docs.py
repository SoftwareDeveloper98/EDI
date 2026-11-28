import re
import unittest

from tests import ROOT

LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)|!\[[^\]]*\]\(([^)\s]+)\)")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*$", re.MULTILINE)


def slug(heading: str) -> str:
    """GitHub-style anchor for a Markdown heading."""
    text = re.sub(r"[`*_]|\[|\]|\([^)]*\)", "", heading) if heading.count("(") != heading.count(")") else heading
    text = re.sub(r"<[^>]+>", "", text.lower())
    text = re.sub(r"[^\w\- ]", "", text)
    return text.strip().replace(" ", "-")


def markdown_files():
    return [p for p in ROOT.rglob("*.md") if ".git" not in p.parts and "src" not in p.parts]


class DocumentationTests(unittest.TestCase):
    def test_relative_links_and_anchors_resolve(self):
        problems = []
        for md in markdown_files():
            text = md.read_text(encoding="utf-8")
            for match in LINK.finditer(text):
                target = (match.group(1) or match.group(2)).strip("<>")
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                path_part, _, anchor = target.partition("#")
                dest = md if not path_part else (md.parent / path_part).resolve()
                if not dest.exists():
                    problems.append(f"{md.relative_to(ROOT)}: broken link {target}")
                elif anchor and dest.suffix == ".md":
                    anchors = {slug(h) for h in HEADING.findall(dest.read_text(encoding="utf-8"))}
                    if anchor not in anchors:
                        problems.append(f"{md.relative_to(ROOT)}: missing anchor {target}")
        self.assertEqual(problems, [])

    def test_readme_lists_every_shipped_package(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for package in sorted((ROOT / "solutions").glob("*.zip")):
            self.assertIn(f"solutions/{package.name}", readme, package.name)

    def test_changelog_has_an_entry_for_the_shipped_version(self):
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        for package in sorted((ROOT / "solutions").glob("*.zip")):
            version = ".".join(package.stem.rsplit("_", 4)[1:])
            self.assertIn(f"## [{version}]", changelog, package.name)


if __name__ == "__main__":
    unittest.main()
