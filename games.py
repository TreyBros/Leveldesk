"""Per-user game library. Only registered project data is served by the launcher."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from desk import Desk, local, lock, write, sha, view
from handoff import reason

VERSION = "1.2.0"
HOME = (
    Path(os.environ.get("LEVELDESK_HOME", Path.home() / ".leveldesk"))
    .expanduser()
    .absolute()
)
DESKTOP = (
    Path(os.environ.get("LEVELDESK_DESKTOP", Path.home() / "Desktop"))
    .expanduser()
    .absolute()
)
RUNTIME = HOME / "launcher"
PORT = 8644


def key(root):
    return hashlib.sha256(os.fsencode(str(root))).hexdigest()[:20]


def records():
    p = local(HOME, "games.json")
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf8"))


def register(root):
    root = Path(root).resolve(strict=True)
    folder = local(root, ".leveldesk")
    Desk(folder).read()
    if not local(folder, "installed.json").is_file():
        raise ValueError("Connect this game first")
    HOME.mkdir(parents=True, exist_ok=True)
    with lock(HOME):
        items = records()
        stat = folder.stat()
        identity = [stat.st_dev, stat.st_ino]
        # Moving a folder on the same disk keeps its identity. Never merge copies.
        for old, row in list(items.items()):
            if (
                row.get("identity") == identity
                and stat.st_ino
                and not Path(row["root"]).exists()
            ):
                items.pop(old)
        items[key(root)] = dict(root=str(root), identity=identity)
        write(HOME / "games.json", json.dumps(items, indent=2))
    return key(root)


def forget(game):
    with lock(HOME):
        items = records()
        if game not in items:
            raise ValueError("Refresh the library")
        del items[game]
        write(HOME / "games.json", json.dumps(items, indent=2))


def board(game, items=None):
    row = (items if items is not None else records()).get(game)
    if not row:
        raise ValueError("Game is not registered")
    root = Path(row["root"])
    if not root.is_absolute() or key(root) != game or root.resolve() != root:
        raise ValueError("Reconnect the game at its new location")
    folder = local(root, ".leveldesk")
    if not local(folder, "installed.json").is_file():
        raise ValueError("Game is unavailable")
    return Desk(folder)


def library():
    items = records()
    games = []
    for game, row in reversed(list(items.items())):
        info = dict(id=game, root=row["root"], name=Path(row["root"]).name)
        try:
            db = board(game, items)
            data = db.read()
            cards = [view(i) for i in data["items"]]
            info.update(
                available=True,
                proof=data.get("proof", "video"),
                reviews=sum(
                    c["state"] == "pending" and not c["blocked"] for c in cards
                ),
                tasks=sum(bool(reason(c)) for c in cards),
                updated=max((c["updated"] for c in cards), default=""),
            )
        except (ValueError, OSError, TypeError, KeyError, IndexError, StopIteration):
            info.update(available=False)
        games.append(info)
    return sorted(
        games, key=lambda g: (g["available"], g.get("updated", "")), reverse=True
    )


def shortcut():
    if sys.platform == "win32":
        return (
            "Leveldesk Games.cmd",
            '@echo off\r\nrem Leveldesk managed launcher\r\nif not defined LEVELDESK_HOME set "LEVELDESK_HOME=%USERPROFILE%\\.leveldesk"\r\npy -3 -I -c "import sys,runpy;sys.path.insert(0,sys.argv.pop(1));runpy.run_module(\'leveldesk\',run_name=\'__main__\')" "%LEVELDESK_HOME%\\launcher" games\r\nif errorlevel 1 pause\r\n',
        )
    suffix = "command" if sys.platform == "darwin" else "sh"
    return (
        "Leveldesk Games." + suffix,
        """#!/bin/sh
# Leveldesk managed launcher
exec python3 -I -c 'import sys,runpy;sys.path.insert(0,sys.argv.pop(1));runpy.run_module("leveldesk",run_name="__main__")' "${LEVELDESK_HOME:-$HOME/.leveldesk}/launcher" games
""",
    )


def install():
    """Refresh from the trusted distribution only. Never run a registered project's code."""
    src = Path(__file__).resolve().parent
    if not (src / "connect.py").is_file():
        raise ValueError("Use the full starter or installer to create the launcher")
    HOME.mkdir(parents=True, exist_ok=True)
    with lock(HOME):
        local(HOME, "launcher").mkdir(exist_ok=True)
        manifest = local(RUNTIME, "managed.json")
        prior = json.loads(manifest.read_text()) if manifest.exists() else {}
        if tuple(map(int, prior.get("version", "0").split("."))) > tuple(
            map(int, VERSION.split("."))
        ):
            raise ValueError("Keeping the newer Desktop launcher")
        paths = [
            "leveldesk.py",
            "desk.py",
            "handoff.py",
            "games.py",
            "connect.py",
            "capture.py",
            "record.cjs",
            "LICENSE",
            "GUIDE.md",
            "runtime-ignore",
            ".gdignore",
        ]
        for group in ("web", "skills"):
            paths.extend(
                p.relative_to(src).as_posix()
                for p in (src / group).rglob("*")
                if p.is_file()
                and p.suffix in (".js", ".html", ".css", ".svg", ".md", ".yaml")
            )
        digests = {}
        pending = []
        for rel in paths:
            dest = RUNTIME
            for part in Path(rel).parts:
                dest = local(dest, part)
            source = src / rel
            digests[rel] = sha(source)
            if dest.exists():
                digest = sha(dest)
                if digest == digests[rel]:
                    continue
                if digest != prior.get("files", {}).get(rel):
                    raise ValueError("Local launcher edit preserved at " + str(dest))
            pending.append((source, dest))
        for source, dest in pending:
            dest.parent.mkdir(parents=True, exist_ok=True)
            write(dest, source.read_bytes().decode("utf8"))

        name, script = shortcut()
        DESKTOP.mkdir(exist_ok=True, parents=True)
        path = local(DESKTOP, name)
        if (
            path.exists()
            and path.read_bytes() != script.encode()
            and sha(path) != prior.get("shortcut")
        ):
            raise ValueError("Existing shortcut left untouched at " + str(path))
        if not path.exists() or path.read_bytes() != script.encode():
            write(path, script)
        path.chmod(0o755)
        write(
            manifest,
            json.dumps(dict(version=VERSION, files=digests, shortcut=sha(path))),
        )
        return path


def pick():
    if sys.platform == "darwin":
        answer = subprocess.run(
            [
                "osascript",
                "-e",
                'POSIX path of (choose folder with prompt "Choose a trusted game folder for Leveldesk")',
            ],
            capture_output=True,
            text=True,
        )
        return answer.stdout.strip()
    if sys.platform == "win32":
        answer = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-STA",
                "-Command",
                "Add-Type -AssemblyName System.Windows.Forms\n"
                "$f = New-Object System.Windows.Forms.FolderBrowserDialog\n"
                "$f.Description = 'Choose a trusted game folder for Leveldesk'\n"
                "if ($f.ShowDialog() -eq 'OK') { $f.SelectedPath }",
            ],
            capture_output=True,
            text=True,
        )
        return answer.stdout.strip()
    return input("Path to your game folder (blank to cancel): ").strip()


def choose():
    if sys.platform not in ("win32", "darwin"):
        raise ValueError("On Linux, run the installer from the game folder.")
    path = pick()
    if not path:
        return {}
    root = Path(path).resolve(strict=True)
    from connect import connect

    connect(root)
    return {"id": register(root)}


def registered(root):
    try:
        return _registered(root)
    except (ValueError, OSError, KeyError, TypeError):
        # An offline or damaged user library must not interrupt a project-local submission.
        return False


def _registered(root):
    """Use an existing desktop connection, including after a same-disk move."""
    if not (RUNTIME / "managed.json").is_file():
        return False
    items = records()
    if key(root) in items:
        return True
    stat = (root / ".leveldesk").stat()
    if stat.st_ino and any(
        r.get("identity") == [stat.st_dev, stat.st_ino] and not Path(r["root"]).exists()
        for r in items.values()
    ):
        register(root)
        return True
    return False


def launch(*args):
    if not (RUNTIME / "managed.json").is_file():
        raise ValueError("Install the Desktop launcher from the starter first.")
    return subprocess.call(
        [
            sys.executable,
            "-I",
            "-c",
            "import sys,runpy;sys.path.insert(0,sys.argv.pop(1));runpy.run_module('leveldesk',run_name='__main__')",
            str(RUNTIME),
            "games",
            *args,
        ]
    )
