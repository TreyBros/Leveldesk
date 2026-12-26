"""Build a deterministic Python zipapp from a small, explicit allowlist."""

import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]


def build(dest):
    runtime = [
        "leveldesk.py",
        "desk.py",
        "handoff.py",
        "games.py",
        "capture.py",
        "record.cjs",
        "connect.py",
        "LICENSE",
        "GUIDE.md",
        ".gdignore",
        "runtime-ignore",
        "web/index.html",
        "web/app.js",
        "web/style.css",
        "web/mark.svg",
        "web/games.html",
        "web/games.js",
    ]
    files = {name: ROOT / name for name in runtime}
    for name in ["review", "journey", "release"]:
        for f in ["SKILL.md", "agents/openai.yaml"]:
            key = f"skills/leveldesk-{name}/{f}"
            files[key] = ROOT / key
    files["__main__.py"] = ROOT / "tools/installer.py"
    dest.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(dest, "w") as z:
        for key, p in sorted(files.items()):
            info = ZipInfo(key)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(
                info, p.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9
            )
    return hashlib.sha256(dest.read_bytes()).hexdigest()


if __name__ == "__main__":
    dest = ROOT / "dist/leveldesk.pyz"
    print(build(dest), dest.name)
