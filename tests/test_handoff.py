import json
import os
import subprocess
import sys
import unittest
import tempfile
from pathlib import Path
from tools.package import build
from desk import Desk, Conflict
from test_leveldesk import Sandbox, HERE
from handoff import brief
from leveldesk import snapshot


class Handoff(Sandbox):
    def setUp(self):
        super().setUp()
        self.install()
        self.db = Desk(self.root / ".leveldesk")
        self.db.act(
            dict(
                action="submit",
                id="landing",
                rev=0,
                data=dict(title="Landing", summary="Test", checks="Previous test"),
            ),
            HERE / "demo/crossing.mp4",
        )

    def test_agent_swap(self):
        self.db.act(
            dict(
                action="decision",
                state="changes",
                id="landing",
                rev=1,
                note="Hold",
                second=3.6,
            )
        )
        self.db.act(
            dict(
                action="checkpoint",
                id="landing",
                rev=2,
                by="First",
                done="Updated",
                next="Gamepad",
            )
        )
        result = json.loads(self.cli("handoff", "landing").stdout)
        self.assertEqual(result["card"]["checkpoint"]["next"], "Gamepad")
        self.assertEqual(result["card"]["rev"], 3)
        self.assertEqual(result["feedback"][0]["number"], 2)
        self.assertEqual(result["feedback"][0]["second"], 3.6)
        self.assertTrue(Path(result["feedback"][0]["evidence"]["file"]).exists())
        self.assertEqual(
            json.loads(self.cli("handoff").stdout)["queue"][0]["reason"], "resume"
        )
        with self.assertRaises(Conflict):
            self.db.act(
                dict(
                    action="checkpoint",
                    id="landing",
                    rev=2,
                    by="Other",
                    done="Part",
                    next="Action",
                )
            )
        self.db.act(
            dict(
                action="submit",
                id="landing",
                rev=3,
                note="Test",
                data={},
                blocked="Controller missing",
            )
        )
        result = brief(snapshot(self.db), "landing", self.db.folder)
        self.assertIsNone(result["card"]["checkpoint"])
        self.assertEqual(result["reason"], "proof")
        self.assertEqual(result["card"]["checks"], "")
        self.assertIsNone(result["evidence"])
        self.assertEqual(
            result["feedback"][0]["evidence"]["file"],
            str(
                self.db.folder
                / "media"
                / self.db.read()["items"][0]["events"][0]["data"]["media"]
            ),
        )
        self.db.act(
            dict(
                action="decision", state="discarded", id="landing", rev=4, note="Cancel"
            )
        )
        self.assertFalse(json.loads(self.cli("handoff").stdout)["queue"])
        self.assertFalse(json.loads(self.cli("feedback").stdout))

    def test_approval_note_and_dependencies(self):
        self.db.act(
            dict(action="decision", id="landing", rev=1, state="approved", note="Nice")
        )
        self.db.act(
            dict(
                action="submit",
                id="next",
                rev=0,
                data=dict(
                    title="Next", summary="Go", stage="plan", requires=["landing"]
                ),
            )
        )
        self.db.act(dict(action="decision", id="next", rev=1, state="approved"))
        status = brief(snapshot(self.db), None, self.db.folder)
        self.assertEqual(
            [(i["id"], i["reason"]) for i in status["queue"]],
            [("next", "approved idea")],
        )
        self.assertEqual(
            brief(snapshot(self.db), "landing", self.db.folder)["unlocks"][0]["id"],
            "next",
        )
        self.assertFalse(json.loads(self.cli("feedback").stdout))

    def test_proof_changed_before_approval(self):
        next((self.db.folder / "media").glob("*.mp4")).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "missing or changed"):
            self.db.act(dict(action="decision", id="landing", rev=1, state="approved"))


class Desktop(unittest.TestCase):
    def test_installer_library(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d).resolve()
            kit = base / "leveldesk.pyz"
            build(kit)
            home = base / "leveldesk home"
            desktop = base / "My Desktop"
            env = dict(
                os.environ, LEVELDESK_HOME=str(home), LEVELDESK_DESKTOP=str(desktop)
            )

            def run(*args):
                return subprocess.check_output(
                    [sys.executable, *args], env=env, cwd=base, text=True, timeout=25
                )

            a = base / "A" / "My Game"
            b = base / "B" / "My Game"
            a.mkdir(parents=True)
            b.mkdir(parents=True)
            run(kit, a, "--dry-run")
            self.assertFalse(home.exists())
            run(kit, a, "--no-open", "--no-desktop")
            self.assertFalse(home.exists())
            run(kit, "--launcher")
            shortcut = next(desktop.iterdir())
            self.assertIn("Leveldesk Games", shortcut.name)
            for game in (a, b, a):
                run(kit, game, "--no-open")

            def roots():
                return sorted(
                    i["root"]
                    for i in json.loads((home / "games.json").read_text()).values()
                )

            self.assertEqual(roots(), sorted(map(str, (a, b))))
            moved = a.rename(a.parent / "New Game")
            run(kit, moved, "--no-open")
            self.assertEqual(roots(), sorted(map(str, (moved, b))))
            self.assertIn("OK", run(moved / ".leveldesk/leveldesk.py", "doctor"))
            shortcut.write_text("keep user edits")
            run(kit, b, "--no-open")
            self.assertEqual(shortcut.read_text(), "keep user edits")
