#!/usr/bin/env python3
"""Leveldesk • a local game review workspace."""

import argparse
import hashlib
import json
import mimetypes
import re
import secrets
import sys
import tempfile
from capture import capture, FORMATS
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from desk import (
    proof_mode,
    Conflict,
    Desk,
    asset,
    draft,
    inspect_project,
    local,
    sha,
    view,
)

HERE = Path(__file__).resolve().parent
INSTALLED = HERE.name == ".leveldesk" and (HERE / "installed.json").is_file()
ROOT = HERE.parent if INSTALLED else HERE / "demo"
FOLDER = HERE if INSTALLED else HERE / ".playground"
PORT = (
    8643
    if not INSTALLED
    else 9000
    + int.from_bytes(hashlib.sha256(str(ROOT).encode()).digest()[:2], "big") % 14000
)
WEB = ("index.html", "app.js", "style.css", "mark.svg")


def workspace():
    if not INSTALLED:
        local(HERE, ".playground")
        from demo.sample import setup

        setup(FOLDER)
    return Desk(FOLDER)


def snapshot(db):
    data = db.read()
    cards = [view(i) for i in data["items"]]
    return dict(
        proof=proof_mode(data),
        cards=cards,
        draft=draft(data),
        releases=data["releases"],
    )


def audit(db):
    data = db.read()
    for i in data["items"]:
        for e in i["events"]:
            name = e.get("data", {}).get("media")
            if name and sha(asset(db.folder, name)) != name.split(".")[0]:
                raise ValueError("Media mismatch for " + i["id"])
    if db.folder.name == ".leveldesk":
        root = db.folder.parent
        cfg = json.loads((db.folder / "installed.json").read_text(encoding="utf8"))
        for key, digest in cfg["files"].items():
            p = root / key
            if root not in p.resolve().parents or sha(p) != digest:
                raise ValueError("Changed or missing file " + key)
        for kind, n in [("codex", "AGENTS.md"), ("claude", "CLAUDE.md")]:
            if cfg["agents"] in ("both", kind) and "<!-- leveldesk:start -->" not in (
                root / n
            ).read_text(encoding="utf8"):
                raise ValueError("Missing integration in " + n)
    return len(data["items"])


def handler(db, project, token, signature):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, status, body, mime="application/json", headers=None):
            if isinstance(body, (list, dict)):
                body = json.dumps(body, ensure_ascii=True).encode()
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cache-Control", "no-store")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
            )
            for k, v in (headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def allowed(self, write=False):
            host = "127.0.0.1:" + str(self.server.server_port)
            ok = self.headers.get("Host") == host
            if write:
                ok = (
                    ok
                    and self.headers.get("Origin") == "http://" + host
                    and self.headers.get("X-Desk") == token
                )
            if not ok:
                self.reply(403, {"error": "Open the local dashboard to continue"})
            return ok

        def stream(self, name):
            if not any(
                e.get("data", {}).get("media") == name
                for i in db.read()["items"]
                for e in i["events"]
            ):
                return self.reply(404, {})
            path = asset(db.folder, name)
            size = path.stat().st_size
            start, end = 0, size - 1
            part = self.headers.get("Range")
            if part:
                m = re.fullmatch(r"bytes=(\d*)-(\d*)", part)
                if not m or not any(m.groups()):
                    return self.reply(
                        416, {}, headers={"Content-Range": f"bytes */{size}"}
                    )
                a, b = m.groups()
                start = int(a) if a else max(0, size - int(b))
                if a and b:
                    end = min(end, int(b))
                if end < start:
                    return self.reply(
                        416, {}, headers={"Content-Range": f"bytes */{size}"}
                    )
            with path.open("rb") as f:
                f.seek(start)
                self.send_response(206 if part else 200)
                self.send_header(
                    "Content-Type",
                    mimetypes.guess_type(name)[0] or "application/octet-stream",
                )
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header(
                    "Content-Security-Policy", "default-src 'none'; sandbox"
                )
                self.send_header("Accept-Ranges", "bytes")
                if part:
                    self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
                n = end - start + 1
                self.send_header("Content-Length", str(n))
                self.end_headers()
                while n:
                    chunk = f.read(min(n, 262144))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    n -= len(chunk)

        def do_GET(self):
            if not self.allowed():
                return
            try:
                path = urlsplit(self.path).path
                if path == "/api/id":
                    return self.reply(200, dict(id=signature))
                if path == "/api/board":
                    return self.reply(
                        200, dict(snapshot(db), token=token, demo=not INSTALLED)
                    )
                if path == "/api/project":
                    return self.reply(200, project())
                if path.startswith("/media/"):
                    return self.stream(path[7:])
                name = "index.html" if path == "/" else path[1:]
                if name in WEB:
                    mime = (
                        "text/javascript"
                        if name.endswith(".js")
                        else mimetypes.guess_type(name)[0]
                    )
                    return self.reply(
                        200,
                        local(HERE / "web", name).read_bytes(),
                        mime + "; charset=utf-8",
                    )
                self.reply(404, {})
            except (BrokenPipeError, ConnectionResetError):
                pass
            except (OSError, ValueError, KeyError, TypeError):
                self.reply(
                    422,
                    {"error": "Could not read this file. Run doctor in the terminal."},
                )

        def do_POST(self):
            if not self.allowed(True):
                return
            try:
                n = int(self.headers.get("Content-Length", 0))
                if (
                    self.path != "/api/review"
                    or not 0 < n <= 65536
                    or self.headers.get_content_type() != "application/json"
                ):
                    return self.reply(400, {"error": "Invalid request"})
                q = json.loads(self.rfile.read(n))
                if not isinstance(q, dict) or q.get("action") not in (
                    "submit",
                    "decision",
                    "note",
                    "archive",
                    "proof",
                ):
                    raise ValueError("Invalid action")
                if q["action"] == "submit" and (
                    q.get("rev") != 0 or q.get("data", {}).get("stage") != "plan"
                ):
                    raise ValueError("Use the project CLI to submit a build")
                db.act(q)
                return self.reply(200, snapshot(db))
            except Conflict as exc:
                self.reply(409, {"error": str(exc)})
            except (ValueError, TypeError, KeyError, OSError, AttributeError) as exc:
                self.reply(400, {"error": str(exc)})

    return Handler


def serve(db, port, launch):
    signature = hashlib.sha256(str(db.path).encode()).hexdigest()
    url = "http://127.0.0.1:" + str(port) + "/"
    try:
        server = ThreadingHTTPServer(
            ("127.0.0.1", port),
            handler(
                db, lambda: inspect_project(ROOT), secrets.token_hex(24), signature
            ),
        )
    except OSError:
        try:
            with urllib.request.urlopen(url + "api/id", timeout=1) as r:
                if json.load(r)["id"] != signature:
                    raise ValueError
        except (KeyError, OSError, ValueError):
            raise ValueError("Port busy. Choose another using --port.")
        print("Already running", url)
        if launch:
            webbrowser.open(url)
        return
    url = "http://127.0.0.1:" + str(server.server_port) + "/"
    with server:
        print("Leveldesk", url, "· Ctrl+C to stop", flush=True)
        if launch:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def cli():
    p = argparse.ArgumentParser(description=__doc__)
    cmds = p.add_subparsers(dest="cmd")
    if not INSTALLED:
        add = cmds.add_parser(
            "attach", help="Install an independent copy into a game and open it"
        )
        add.add_argument("folder", type=Path)
        add.add_argument(
            "--agents", choices=["both", "codex", "claude", "none"], default="both"
        )
        add.add_argument("--dry-run", action="store_true")
        add.add_argument("--no-open", action="store_true")
    for k in ["open", "serve"]:
        arg = cmds.add_parser(
            k,
            help="Start the local dashboard" + (" and browser" if k == "open" else ""),
        )
        arg.add_argument("--port", type=int, default=PORT)
    for k in ["status", "feedback", "journey", "notes", "doctor", "scan"]:
        cmds.add_parser(k)
    cmds.add_parser("proof", help="Show the current project capture requirement")
    arg = cmds.add_parser("show")
    arg.add_argument("id")
    sub = cmds.add_parser(
        "submit", help="Record a plan or a verified change for human review"
    )
    sub.add_argument("id")
    sub.add_argument(
        "--rev",
        required=True,
        type=int,
        help="Current event count, zero for a new card",
    )
    for field in "title summary area source checks note unlock outcome release".split():
        sub.add_argument("--" + field)
    sub.add_argument("--track", choices=["none", "main", "side"])
    sub.add_argument("--order", type=int)
    sub.add_argument("--stage", choices=["built", "plan"])
    sub.add_argument("--requires", nargs="*")
    source = sub.add_mutually_exclusive_group()
    source.add_argument(
        "--media", type=Path, help="Existing capture in the selected format"
    )
    source.add_argument(
        "--url", help="Record a trusted local web game replay with Playwright"
    )
    source.add_argument(
        "--frames", type=Path, help="Rendered game folder of ordered PNGs"
    )
    source.add_argument(
        "--blocked", help="Explain why this build cannot be captured yet"
    )
    sub.add_argument(
        "--seconds",
        type=float,
        default=6,
        help="Web recording duration or screenshot time (1–60)",
    )
    sub.add_argument(
        "--fps", type=int, default=30, help="Frame rate of the PNG sequence"
    )
    sub.add_argument("--addresses", type=int, nargs="+")
    args = p.parse_args()
    if args.cmd == "attach":
        from connect import connect

        connect(args.folder, args.dry_run, args.agents)
        if not args.dry_run and not args.no_open:
            import subprocess

            return subprocess.call(
                [
                    sys.executable,
                    str(args.folder.resolve() / ".leveldesk/leveldesk.py"),
                    "open",
                ]
            )
        return 0
    db = workspace()
    if args.cmd in (None, "open", "serve"):
        port = getattr(args, "port", PORT)
        if not 0 <= port <= 65535:
            raise ValueError("Use a port from 0 to 65535")
        return serve(db, port, args.cmd != "serve")
    if args.cmd == "doctor":
        print(
            "OK ·",
            audit(db),
            "cards ·",
            inspect_project(ROOT)["engine"],
            "·",
            db.folder,
        )
        return
    data = snapshot(db)
    cards = data["cards"]
    if args.cmd == "proof":
        print(
            json.dumps(
                dict(
                    mode=data["proof"],
                    formats=FORMATS[data["proof"]],
                    description="Capture current gameplay and describe the visible result. Use --url, --frames or --media. If unavailable use --blocked with the reason.",
                )
            )
        )
        return
    if args.cmd == "submit":
        q = vars(args).copy()
        for key in (
            "cmd",
            "id",
            "rev",
            "note",
            "media",
            "url",
            "frames",
            "seconds",
            "fps",
            "blocked",
            "addresses",
        ):
            q.pop(key)
        request = dict(
            expected=data["proof"],
            blocked=args.blocked or "",
            action="submit",
            id=args.id,
            rev=args.rev,
            note=args.note or "",
            addresses=args.addresses or [],
            data={k: v for k, v in q.items() if v is not None},
        )
        with tempfile.TemporaryDirectory() as work:
            item = db.act(request, capture(args, data["proof"], Path(work)))
        print(
            item["id"],
            "revision",
            item["rev"],
            "· proof needed" if item["blocked"] else "· pending review",
        )
        print(f"http://127.0.0.1:{PORT}/#inbox/{item['id']}")
        return
    if args.cmd == "show":
        one = next((c for c in cards if c["id"] == args.id), None)
        if not one:
            raise ValueError("Unknown card")
        result = one
    elif args.cmd == "scan":
        result = inspect_project(ROOT)
    elif args.cmd == "notes":
        result = {k: data[k] for k in ("draft", "releases")}
    else:
        if args.cmd == "journey":
            cards = sorted(
                (c for c in cards if c["track"] != "none"), key=lambda v: v["order"]
            )
        if args.cmd == "feedback":
            cards = [
                c for c in cards if c["open"] or c["state"] == "changes" or c["blocked"]
            ]
        result = [{k: v for k, v in c.items() if k != "events"} for c in cards]
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        sys.exit(cli())
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit("Leveldesk · " + str(exc))
