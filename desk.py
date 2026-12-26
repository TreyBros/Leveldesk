"""Leveldesk's local, revision-checked review log. No game code is imported."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from capture import FORMATS, check_media

MEDIA = {".png", ".webp", ".jpg", ".jpeg", ".mp4", ".webm", ".gif", ".wav", ".mp3"}
KEY = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")
ASSET = re.compile(r"[a-f0-9]{64}\.[a-z0-9]+")
CHOICES = ("pending", "changes", "approved", "discarded")
FIELDS = dict(
    title="",
    summary="",
    area="Gameplay",
    stage="built",
    track="none",
    order=0,
    requires=[],
    unlock="",
    outcome="",
    source="",
    checks="",
    media="",
    release="",
)


class Conflict(ValueError):
    pass


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def write(path, text):
    """Atomic replacement in the same filesystem, also on Windows."""
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", dir=path.parent, delete=False, encoding="utf8", newline=""
        ) as f:
            tmp = Path(f.name)
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(path)
    finally:
        if tmp:
            tmp.unlink(missing_ok=True)


def local(folder, name):
    path = folder / name
    if path.is_symlink() or path.resolve().parent != folder.resolve():
        raise ValueError("Expected a local file in " + folder.name)
    return path


@contextmanager
def lock(folder):
    with local(folder, ".lock").open("a+b") as f:
        if os.name == "nt":
            import msvcrt

            if f.tell() == 0:
                f.write(b"0")
                f.flush()
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(f, fcntl.LOCK_EX)
        # Closing the file releases the lock, including after a failed command.
        yield


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def asset(folder, name):
    if not ASSET.fullmatch(name) or Path(name).suffix not in MEDIA:
        raise ValueError("Unsupported media name")
    return local(local(folder, "media"), name)


def import_media(folder, src):
    src = Path(src)
    ext = src.suffix.lower()
    if ext not in MEDIA or not src.is_file() or not src.stat().st_size:
        raise ValueError(
            "Supply a nonempty recording or image. Supported formats "
            + ", ".join(sorted(MEDIA))
        )
    name = sha(src) + ext
    target = asset(folder, name)
    target.parent.mkdir(exist_ok=True)
    if target.exists() and sha(target) != name.split(".")[0]:
        raise ValueError(
            "Stored proof was modified. Restore the original file before continuing."
        )
    if not target.exists():
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
            stage = Path(tmp.name)
        try:
            shutil.copyfile(src, stage)
            if sha(stage) != name.split(".")[0]:
                raise ValueError("Recording changed during import")
            stage.replace(target)
        finally:
            stage.unlink(missing_ok=True)
    return name


def newest(item):
    return next(e for e in reversed(item["events"]) if e["kind"] == "submit")


def view(item):
    events = item["events"]
    latest = newest(item)
    state = "pending"
    checkpoint = None
    answered = set()
    for n, e in enumerate(events, 1):
        if e["kind"] == "submit":
            state = "pending"
            answered.update(e["addresses"])
            checkpoint = None
        elif e["kind"] == "checkpoint":
            checkpoint = e
        elif e["kind"] == "decision":
            state = e["state"]
            if state == "discarded" or (
                state == "approved" and latest["data"]["stage"] == "built"
            ):
                checkpoint = None
    notes = [
        dict(e, number=n)
        for n, e in enumerate(events, 1)
        if e.get("note")
        and (e["kind"] == "note" or e.get("state") == "changes")
        and n not in answered
    ]
    return dict(
        latest["data"],
        id=item["id"],
        rev=len(events),
        state=state,
        checkpoint=checkpoint,
        proof=latest.get("proof"),
        blocked=latest.get("blocked", ""),
        open=notes,
        version=latest["version"],
        updated=events[-1]["at"],
        events=events,
    )


def draft(board):
    archived = {(i["id"], i["version"]) for r in board["releases"] for i in r["items"]}
    return [
        dict(id=v["id"], version=v["version"], text=v["release"])
        for v in map(view, board["items"])
        if v["state"] == "approved"
        and v["stage"] == "built"
        and v["release"]
        and (v["id"], v["version"]) not in archived
    ]


def proof_mode(board):
    mode = board.get("proof", "video")
    if mode not in FORMATS:
        raise ValueError("Choose video or image proof")
    return mode


def validate(board):
    proof_mode(board)
    if board["schema"] != 1:
        raise ValueError("Incompatible data format")
    index = {v["id"]: v for v in map(view, board["items"])}
    if len(index) != len(board["items"]):
        raise ValueError("Duplicate review IDs")
    for key, v in index.items():
        for event in v["events"]:
            proof = event.get("data", {}).get("media")
            if proof and (
                not ASSET.fullmatch(proof) or Path(proof).suffix not in MEDIA
            ):
                raise ValueError("Invalid evidence name")

        if not KEY.fullmatch(key) or v["state"] not in CHOICES:
            raise ValueError("Invalid ID or review state")
        if v["stage"] not in ("plan", "built") or v["track"] not in (
            "main",
            "side",
            "none",
        ):
            raise ValueError("Invalid stage or track")
        if type(v["order"]) is not int or v["order"] < 0:
            raise ValueError("Order must be a nonnegative integer")
        if not v["title"] or not v["summary"] or not v["area"]:
            raise ValueError("Enter a title, area and description")
        if not isinstance(v["requires"], list) or len(set(v["requires"])) != len(
            v["requires"]
        ):
            raise ValueError("Use a unique list of prerequisites")
        for dep in v["requires"]:
            if dep not in index:
                raise ValueError("Missing prerequisite " + dep)
    stack, done = set(), set()

    def visit(key):
        if key in stack:
            raise ValueError("Dependency loop through " + key)
        if key not in done:
            stack.add(key)
            for dep in index[key]["requires"]:
                visit(dep)
            stack.remove(key)
            done.add(key)

    for key in index:
        visit(key)


def text(value, limit=4000):
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError(f"Expected text up to {limit} characters")
    return value.strip()


class Desk:
    def __init__(self, folder):
        self.folder = Path(folder).resolve()
        self.path = local(self.folder, "board.json")

    def read(self):
        data = json.loads(self.path.read_text(encoding="utf8"))
        validate(data)
        return data

    def save(self, data):
        validate(data)
        write(self.path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")

    def act(self, request, proof=None):
        with lock(self.folder):
            return self._apply(self.read(), request, proof)

    def _apply(self, data, q, proof):
        action = q["action"]
        mode = proof_mode(data)
        if action == "proof":
            if q.get("expected") != mode:
                raise Conflict("Proof setting changed. Refresh before saving.")
            data["proof"] = q["mode"]
            self.save(data)
            return data["proof"]
        if action == "archive":
            tag = text(q["tag"], 64)
            if not tag or any(r["tag"] == tag for r in data["releases"]):
                raise ValueError("Use a new release label")
            items = draft(data)
            if not items:
                raise ValueError("No approved player notes to archive")
            if q.get("snapshot") != items:
                raise Conflict("Draft changed. Review it again.")
            row = dict(tag=tag, at=stamp(), items=items)
            data["releases"].append(row)
            self.save(data)
            return row
        key = text(q["id"], 64)
        if not KEY.fullmatch(key):
            raise ValueError(
                "Use a lowercase ID with letters, numbers, underscores or dashes"
            )
        item = next((i for i in data["items"] if i["id"] == key), None)
        if not item:
            if action != "submit":
                raise ValueError("Unknown review")
            item = dict(id=key, events=[])
            data["items"].append(item)
        events = item["events"]
        if type(q["rev"]) is not int or q["rev"] != len(events):
            raise Conflict(
                "Someone updated this card. Refresh and check the latest feedback."
            )
        old = view(item) if events else None
        event = dict(kind=action, at=stamp(), note=text(q.get("note", "")))
        if action == "submit":
            patch = q["data"]
            if not isinstance(patch, dict) or set(patch) - (set(FIELDS) - {"media"}):
                raise ValueError("Unexpected fields. Attach evidence with --media.")
            if old and old["state"] == "discarded":
                raise ValueError("Reopen the discarded item in the dashboard first")
            if old and not event["note"]:
                raise ValueError("Describe what changed in this revision")
            fields = {**(newest(item)["data"] if old else FIELDS), **patch}
            # Results only apply to the take that was actually tested.
            fields["checks"] = patch.get("checks", "")
            for k, default in FIELDS.items():
                if isinstance(default, str):
                    fields[k] = text(fields[k], 120 if k in ("title", "area") else 4000)
            replies = q.get("addresses", [])
            valid = [x["number"] for x in old["open"]] if old else []
            if not isinstance(replies, list) or any(
                type(n) is not int or n not in valid for n in replies
            ):
                raise ValueError("Reference only unanswered feedback numbers")
            if q.get("expected", mode) != mode:
                raise Conflict(
                    "Proof setting changed. Check the new format before submitting."
                )
            blocked = text(q.get("blocked", ""), 500)
            if fields["stage"] == "built":
                if blocked and (proof or replies):
                    raise ValueError(
                        "A blocked build cannot attach proof or resolve feedback"
                    )
                if not blocked:
                    if not proof:
                        raise ValueError(
                            f"Fresh {mode} proof required. Use --url, --frames, --media or --blocked with a reason."
                        )
                    check_media(Path(proof), mode)
                event.update(proof=mode, blocked=blocked)
            elif blocked:
                raise ValueError("Plans do not require proof")
            fields["media"] = import_media(self.folder, proof) if proof else ""
            event.update(
                version=old["version"] + 1 if old else 1, data=fields, addresses=replies
            )
        elif action == "checkpoint":
            if old["state"] == "discarded":
                raise ValueError("Discarded work must be reopened by the owner")
            fields = {
                key: text(q[key], 80 if key == "by" else 2000)
                for key in ("by", "done", "next")
            }
            if not all(fields.values()):
                raise ValueError("Specify who worked, what is done and the next step")
            event.update(version=old["version"], **fields)
        elif action in ("decision", "note"):
            if action == "decision":
                state = q["state"]
                if state not in CHOICES:
                    raise ValueError("Unknown decision")
                if state == "approved" and old["blocked"]:
                    raise ValueError("Submit fresh proof before approval")
                if state == "approved" and old["stage"] == "built" and old["proof"]:
                    name = old["media"]
                    path = asset(self.folder, name)
                    if not path.is_file() or sha(path) != name.split(".")[0]:
                        raise ValueError(
                            "Recording missing or changed. Restore the original or submit fresh proof."
                        )
                event.update(state=state)
            if (action == "note" or q.get("state") == "changes") and not event["note"]:
                raise ValueError("Add feedback so the developer knows what to change")
            if "second" in q:
                t = q["second"]
                if type(t) not in (float, int) or not 0 <= t <= 86400:
                    raise ValueError("Invalid timecode")
                event.update(second=t)
            event.update(version=old["version"])
        else:
            raise ValueError("Unknown action")
        events.append(event)
        self.save(data)
        return view(item)


def inspect_project(root):
    """Read file names and recent commit subjects only. Never launch engine or install hooks."""
    root = Path(root)
    engines = [
        ("Godot", "project.godot"),
        ("Unity", "ProjectSettings/ProjectVersion.txt"),
        ("Unreal", "*.uproject"),
        ("GameMaker", "*.yyp"),
        ("Defold", "game.project"),
        ("LÖVE", "main.lua"),
        ("Web", "index.html"),
        ("Web", "package.json"),
    ]
    engine = next((e for e, f in engines if any(root.glob(f))), "Custom")
    types = {
        "Scenes": ".tscn .scn .unity .umap .yymps .collection",
        "Code": ".gd .cs .cpp .h .js .ts .py .lua .rs .gml .swift",
        "Art": ".png .jpg .jpeg .glb .gltf .fbx .webp .svg .aseprite",
        "Audio": ".wav .mp3 .ogg .flac .m4a",
    }
    files = {k: [] for k in types}
    skip = set(
        "library temp obj bin dist build builds node_modules logs packages intermediate binaries saved vendor target deriveddatacache __pycache__ venv".split()
    )
    count = 0
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(
            n
            for n in dirs
            if not n.startswith(".")
            and n.lower() not in skip
            and not (Path(folder) / n).is_symlink()
        )
        if Path(folder) != root and {"leveldesk.py", "connect.py", "desk.py"} <= set(
            names
        ):
            dirs[:] = []
            continue
        for n in sorted(names):
            if n.startswith("."):
                continue
            count += 1
            for k, ext in types.items():
                if Path(n).suffix.lower() in ext.split():
                    files[k].append((Path(folder) / n).relative_to(root).as_posix())
            if count >= 50000:
                break
        if count >= 50000:
            break
    commits = []
    if (root / ".git").exists() and shutil.which("git"):
        try:
            out = subprocess.run(
                [
                    "git",
                    "--no-pager",
                    "--no-optional-locks",
                    "-c",
                    "core.fsmonitor=false",
                    "log",
                    "--no-show-signature",
                    "-10",
                    "--format=%h %s",
                ],
                cwd=root,
                timeout=3,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
            )
            commits = out.stdout.decode("utf8", "replace").splitlines()
        except (OSError, subprocess.TimeoutExpired):
            pass
    title = root.name
    # Read just a project label, without evaluating any engine scripts.
    for filename, pattern in [
        ("project.godot", r'^config/name="([^"]+)"'),
        ("ProjectSettings/ProjectSettings.asset", r"^\s*productName:\s*(.+)$"),
    ]:
        file = root / filename
        if file.is_file() and root.resolve() in file.resolve().parents:
            with file.open(encoding="utf8", errors="replace") as f:
                match = re.search(pattern, f.read(65536), re.M)
                if match:
                    title = match[1].strip()[:100]
                    break
    return dict(
        name=title, engine=engine, files=files, limited=count >= 50000, commits=commits
    )
