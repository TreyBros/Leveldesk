import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.package import build


class QuickStart(unittest.TestCase):
    def test_clean_offline_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            kit = Path(tmp) / "leveldesk.pyz"
            game = Path(tmp) / "My First Game"
            game.mkdir()
            self.assertEqual(build(kit), build(kit))
            with zipfile.ZipFile(kit) as z:
                self.assertFalse(
                    any(n.startswith(("demo/", ".playground/")) for n in z.namelist())
                )
            cmd = [sys.executable, str(kit), ".", "--no-open", "--no-desktop"]
            subprocess.check_output(cmd + ["--dry-run"], cwd=game)
            self.assertEqual(list(game.iterdir()), [])
            subprocess.check_output(cmd, cwd=game)
            cli = [sys.executable, ".leveldesk/leveldesk.py"]
            subprocess.check_output(cli + ["doctor"], cwd=game)
            subprocess.check_output(
                cli
                + [
                    "submit",
                    "scene",
                    "--rev",
                    "0",
                    "--stage",
                    "plan",
                    "--title",
                    "Welcome",
                    "--summary",
                    "First frame",
                ],
                cwd=game,
            )
            subprocess.check_output(cmd, cwd=game)
            kit.unlink()
            data = json.loads(subprocess.check_output(cli + ["status"], cwd=game))
            self.assertEqual(data[0]["id"], "scene")
            for path in ["AGENTS.md", "CLAUDE.md"]:
                self.assertEqual(
                    (game / path).read_text(encoding="utf8").count("leveldesk:start"), 1
                )
