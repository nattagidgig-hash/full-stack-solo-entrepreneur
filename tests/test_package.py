"""Offline checks for a complete skill that remains usable outside the repo."""
import re
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from install import install


class PackageTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)

    def test_installed_skill_resources(self):
        skill = install(self.home)
        self.assertEqual(skill, self.home / ".agents/skills/solo")
        self.assertTrue((skill / "SKILL.md").read_text(encoding="utf-8")
                        .startswith("---\nname: solo\n"))
        for doc in skill.rglob("*.md"):
            for url in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if not url.startswith("https://"):
                    resource = (doc.parent / url).resolve()
                    self.assertIn(skill.resolve(), resource.parents)
                    self.assertTrue(resource.is_file(), url)
        result = subprocess.run(
            [sys.executable, "scripts/load.py", "--visits", "1", "--seconds", "2",
             "--dynamic", "4"], cwd=skill, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_existing_installation_is_preserved(self):
        existing = install(self.home) / "SKILL.md"
        existing.write_text("custom", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            install(self.home)
        self.assertEqual(existing.read_text(encoding="utf-8"), "custom")

    def test_existing_alternate_path(self):
        (self.home / ".codex/skills/solo").mkdir(parents=True)
        with self.assertRaises(FileExistsError):
            install(self.home)
        self.assertFalse((self.home / ".agents/skills/solo").exists())


if __name__ == "__main__":
    unittest.main()
