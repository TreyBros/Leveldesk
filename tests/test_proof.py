import json
import shutil
import unittest
from pathlib import Path

from desk import Conflict, Desk
from test_leveldesk import Sandbox

DEMO = Path(__file__).resolve().parents[1] / "demo"


class Proof(Sandbox):
    def setUp(self):
        super().setUp()
        self.install()
        self.db = Desk(self.root / ".leveldesk")
        self.first = [
            "submit",
            "dash",
            "--rev",
            "0",
            "--title",
            "Dash",
            "--summary",
            "Red trail",
        ]

    def test_legacy_board_and_preference(self):
        board = self.db.read()
        board.pop("proof", None)
        self.db.save(board)
        self.assertEqual(json.loads(self.cli("proof").stdout)["mode"], "video")
        self.assertNotEqual(self.cli(*self.first).returncode, 0)
        self.assertNotEqual(
            self.cli(*self.first, "--media", str(DEMO / "scene0.png")).returncode, 0
        )
        self.assertEqual(self.db.read(), board)
        self.assertEqual(
            self.cli(*self.first, "--media", str(DEMO / "crossing.mp4")).returncode, 0
        )
        change = dict(action="proof", mode="image", expected="video")
        self.db.act(change)
        with self.assertRaises(Conflict):
            self.db.act(change)
        with self.assertRaises(Conflict):
            self.db.act(
                dict(
                    action="submit",
                    id="dash",
                    rev=1,
                    expected="video",
                    note="Old capture",
                    data={},
                ),
                DEMO / "crossing.mp4",
            )
        self.install()
        result = self.cli(
            "submit",
            "dash",
            "--rev",
            "1",
            "--note",
            "New palette",
            "--frames",
            str(DEMO),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        card = json.loads(self.cli("show", "dash").stdout)
        self.assertEqual(card["proof"], "image")
        self.assertTrue(card["media"].endswith(".png"))
        self.assertTrue(card["events"][0]["data"]["media"].endswith(".mp4"))

    def test_capture_failure(self):
        for args in [
            ("--seconds", "0", "--url", "http://localhost/"),
            ("--url", "https://example.com"),
            ("--frames", str(self.root)),
        ]:
            self.assertNotEqual(self.cli(*self.first, *args).returncode, 0)
        bad = self.root / "fake.mp4"
        shutil.copyfile(DEMO / "scene1.png", bad)
        self.assertNotEqual(self.cli(*self.first, "--media", str(bad)).returncode, 0)
        self.assertEqual(self.db.read()["items"], [])

    def test_proof_needed(self):
        self.assertEqual(
            self.cli(*self.first, "--blocked", "Renderer missing").returncode, 0
        )
        self.assertEqual(
            json.loads(self.cli("feedback").stdout)[0]["blocked"], "Renderer missing"
        )
        with self.assertRaisesRegex(ValueError, "proof"):
            self.db.act(dict(action="decision", id="dash", rev=1, state="approved"))
        self.db.act(dict(action="note", id="dash", rev=1, note="Check color"))
        submit = [
            "submit",
            "dash",
            "--rev",
            "2",
            "--note",
            "Changed",
            "--addresses",
            "2",
        ]
        self.assertNotEqual(self.cli(*submit, "--blocked", "Offline").returncode, 0)
        self.assertEqual(
            self.cli(*submit, "--media", str(DEMO / "crossing.mp4")).returncode, 0
        )
        self.db.act(dict(action="decision", id="dash", rev=3, state="approved"))
        self.assertEqual(json.loads(self.cli("feedback").stdout), [])

    @unittest.skipUnless(shutil.which("ffmpeg"), "Optional FFmpeg")
    def test_encoding(self):
        self.assertEqual(
            self.cli(*self.first, "--frames", str(DEMO), "--fps", "4").returncode, 0
        )
        self.assertTrue(
            json.loads(self.cli("show", "dash").stdout)["media"].endswith(".mp4")
        )
        for i in range(4):
            shutil.copyfile(DEMO / "scene0.png", self.root / f"frame{i}.png")
        result = self.cli(
            "submit",
            "dash",
            "--rev",
            "1",
            "--note",
            "Frozen",
            "--frames",
            str(self.root),
            "--fps",
            "4",
        )
        self.assertIn("identical", result.stderr)
