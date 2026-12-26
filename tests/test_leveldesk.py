import contextlib
import http.client
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from connect import HERE, connect
from desk import Conflict, Desk, draft, inspect_project, view
from leveldesk import audit, handler


class Sandbox(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "My Game ü"
        self.root.mkdir()

    def install(self, **flags):
        with contextlib.redirect_stdout(io.StringIO()):
            connect(self.root, **flags)

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, ".leveldesk/leveldesk.py", *args],
            cwd=self.root,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=15,
        )


class Installer(Sandbox):
    def test_preview_is_read_only(self):
        self.install(dry=True)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_install_refresh_and_update(self):
        (self.root / "project.godot").touch()
        for name in ["AGENTS.md", "CLAUDE.md"]:
            (self.root / name).write_bytes(b"# My instructions\r\nKeep me.\r\n")
        self.install()
        self.assertEqual(self.cli("doctor").returncode, 0)
        self.assertEqual(json.loads(self.cli("scan").stdout)["engine"], "Godot")
        self.assertEqual(json.loads(self.cli("status").stdout), [])
        for agent in [".agents", ".claude"]:
            self.assertEqual(len(list((self.root / agent).rglob("SKILL.md"))), 3)
        args = [
            "submit",
            "sprint",
            "--rev",
            "0",
            "--title",
            "Welcome",
            "--summary",
            "Reach the goal",
            "--media",
            str(HERE / "demo/crossing.mp4"),
        ]
        self.assertEqual(self.cli(*args).returncode, 0)
        self.assertNotEqual(self.cli(*args).returncode, 0)
        self.install()
        self.assertEqual(json.loads(self.cli("show", "sprint").stdout)["version"], 1)
        for name in ["AGENTS.md", "CLAUDE.md"]:
            data = (self.root / name).read_bytes()
            self.assertTrue(data.startswith(b"# My instructions\r\nKeep me.\r\n"))
            self.assertEqual(data.count(b"leveldesk:start"), 1)
        self.assertFalse((self.root / ".leveldesk/demo").exists())

    def test_no_overwrite(self):
        target = self.root / ".claude/skills/leveldesk-review/SKILL.md"
        target.parent.mkdir(parents=True)
        target.write_text("mine")
        with self.assertRaises(ValueError):
            self.install()
        self.assertFalse((self.root / ".leveldesk").exists())
        self.assertEqual(target.read_text(), "mine")

    @unittest.skipIf(os.name == "nt", "symlink privilege varies")
    def test_links_refused(self):
        (self.root / ".agents").symlink_to(self.root.parent, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.install()
        self.assertFalse((self.root.parent / "skills").exists())

    def test_unity_and_claude_only(self):
        (self.root / "ProjectSettings").mkdir()
        (self.root / "ProjectSettings/ProjectVersion.txt").touch()
        (self.root / "hero.cs").touch()
        (self.root / "Library").mkdir()
        (self.root / "Library/cached.png").touch()
        self.install(agents="claude")
        self.assertFalse((self.root / "AGENTS.md").exists())
        self.assertEqual(inspect_project(self.root)["engine"], "Unity")
        self.assertEqual(inspect_project(self.root)["files"]["Art"], [])
        self.assertEqual(inspect_project(self.root)["files"]["Code"], ["hero.cs"])
        f = self.root / ".leveldesk/web/style.css"
        f.write_text("local edits")
        with self.assertRaises(ValueError):
            self.install(agents="claude")
        self.assertEqual(f.read_text(), "local edits")


class Reviews(Sandbox):
    def setUp(self):
        super().setUp()
        self.db = Desk(self.root)
        self.db.save({"schema": 1, "items": [], "releases": []})

    def submit(self, key="first", rev=0, proof=None, **data):
        return self.db.act(
            dict(
                id=key,
                rev=rev,
                action="submit",
                note="Revision" if rev else "",
                data={"title": "Start", "summary": "Find the map", **data},
            ),
            proof or HERE / "demo/crossing.mp4",
        )

    def test_history_evidence_and_conflicts(self):
        old = self.submit(proof=HERE / "demo/scene0.png", stage="plan")
        self.db.act(
            dict(
                id="first",
                rev=1,
                action="decision",
                state="changes",
                note="More contrast",
                second=2.2,
            )
        )
        with self.assertRaises(Conflict):
            self.submit(rev=1)
        self.db.act(dict(id="first", rev=2, action="note", note="Check audio"))
        latest = self.db.act(
            dict(
                id="first",
                rev=3,
                action="submit",
                note="Contrast fixed",
                addresses=[2],
                data={},
            )
        )
        self.assertEqual(latest["version"], 2)
        self.assertEqual(latest["state"], "pending")
        self.assertEqual(latest["media"], "")
        self.assertEqual(latest["events"][1]["second"], 2.2)
        self.assertEqual([e["number"] for e in latest["open"]], [3])
        self.assertEqual(audit(self.db), 1)
        (self.root / "media" / old["media"]).write_bytes(b"invalid")
        with self.assertRaises(ValueError):
            audit(self.db)

    def test_archive_only_approved_builds(self):
        self.submit(stage="plan", release="New level")

        def approve(n):
            self.db.act(dict(id="first", rev=n, action="decision", state="approved"))

        approve(1)
        self.assertEqual(draft(self.db.read()), [])
        self.submit(rev=2, stage="built")
        self.assertEqual(draft(self.db.read()), [])
        approve(3)
        expected = draft(self.db.read())
        self.assertEqual(expected[0]["text"], "New level")
        with self.assertRaises(Conflict):
            self.db.act(dict(action="archive", tag="1.0", snapshot=[]))
        self.db.act(dict(action="archive", tag="1.0", snapshot=expected))
        self.assertEqual(draft(self.db.read()), [])
        self.submit(rev=4, release="Better level")
        self.assertEqual(self.db.read()["releases"][0]["items"], expected)

    def test_invalid_edges_and_discard(self):
        self.submit(track="main")
        self.submit("later", track="side", requires=["first"])
        for key in ["later", "missing"]:
            with self.assertRaises(ValueError):
                self.submit(rev=1, requires=[key])
        self.assertEqual(view(self.db.read()["items"][0])["rev"], 1)
        self.db.act(dict(id="first", action="decision", state="discarded", rev=1))
        with self.assertRaises(ValueError):
            self.submit(rev=2)
        self.db.act(dict(id="first", action="decision", state="pending", rev=2))
        self.assertEqual(self.submit(rev=3)["version"], 2)

    def test_concurrent_submit(self):
        from concurrent.futures import ThreadPoolExecutor

        def race(i):
            try:
                self.submit()
                return True
            except Conflict:
                return False

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sum(pool.map(race, range(2))), 1)
        self.assertEqual(audit(self.db), 1)

    def test_http(self):
        card = self.submit(proof=HERE / "demo/crossing.mp4")
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0), handler(self.db, lambda: {}, "nonce", "local")
        )
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        port = server.server_port

        def req(path, body=None, **headers):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
            conn.request(
                "POST" if body else "GET",
                path,
                json.dumps(body) if body else None,
                headers,
            )
            r = conn.getresponse()
            result = (r.status, r.read())
            conn.close()
            return result

        url = "/media/" + card["media"]
        self.assertEqual(req("/api/board", Host="example.org")[0], 403)
        self.assertEqual(req("/../board.json")[0], 404)
        self.assertEqual(req("/media/../board.json")[0], 404)
        self.assertEqual(
            req(url, Range="bytes=2-8"),
            (206, (HERE / "demo/crossing.mp4").read_bytes()[2:9]),
        )
        self.assertEqual(req(url, Range="bytes=99999999-")[0], 416)
        body = dict(action="note", id="first", rev=1, note="More clarity")
        post = "/api/review"
        self.assertEqual(req(post, body)[0], 403)
        headers = {
            "Content-Type": "application/json",
            "X-Desk": "nonce",
            "Origin": f"http://127.0.0.1:{port}",
        }
        self.assertEqual(req(post, body, **headers)[0], 200)
        self.assertEqual(req(post, body, **headers)[0], 409)
        self.assertEqual(
            req(post, body, **{**headers, "Origin": "https://example.org"})[0], 403
        )


if __name__ == "__main__":
    unittest.main()
