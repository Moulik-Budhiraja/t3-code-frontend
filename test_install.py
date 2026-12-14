import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import install


class InstallerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.theme = self.home / "userdata/themes/two-line-sidebar.json"
        self.output = self.home / "frontends/codex-two-line"

    def run_installer(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, str(install.ROOT / "install.py"), *args],
            env=dict(os.environ, T3CODE_HOME=str(self.home)),
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return result.stderr

    def test_theme_only(self):
        for _ in range(2):
            self.run_installer("--theme-only")
        self.assertEqual(self.theme.read_bytes(), install.THEME.read_bytes())
        self.assertFalse(self.output.exists())

    def test_existing_theme(self):
        self.theme.parent.mkdir(parents=True)
        self.theme.write_text("custom")
        self.run_installer("--theme-only", success=False)
        self.assertEqual(self.theme.read_text(), "custom")

    def test_bad_archive(self):
        archive = self.home / "test.app/Contents/Resources/app.asar"
        archive.parent.mkdir(parents=True)
        archive.write_bytes(b"broken")
        self.run_installer("--app", str(self.home / "test.app"), success=False)
        self.assertFalse(self.theme.exists())
        self.assertFalse(self.output.exists())

    def test_wrong_build(self):
        for name in install.EXPECTED:
            with self.assertRaisesRegex(ValueError, "Unsupported"):
                install.customize(name, b"changed")

    @unittest.skipUnless(install.APP.exists(), "Requires T3 Code Beta")
    def test_local_build(self):
        self.run_installer()
        self.assertTrue((self.output / "index.html").is_file())
        self.assertEqual(self.theme.read_bytes(), install.THEME.read_bytes())
        for name, hook in [
            (install.CHAT, "favoriteShortcut(t,e)"),
            (install.PICKER, "useFavoriteKeys(e,x,s)"),
            (install.BINDINGS, "replacedThreadJump(n,shortcutPlatform)"),
            (install.NOTICES, "r!==`cpu`&&r!==`io`"),
        ]:
            self.assertIn(hook, (self.output / name).read_text())
        self.assertTrue(list(self.output.glob("assets/inter-latin-*.woff2")))
        index = self.output / "index.html"
        index.write_text("custom")
        self.run_installer(success=False)
        self.assertEqual(index.read_text(), "custom")
