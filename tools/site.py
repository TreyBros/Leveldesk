"""Render the public playground using only the bundled example and web shell."""

import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from demo.sample import setup  # noqa: E402
from desk import Desk, inspect_project  # noqa: E402
from leveldesk import snapshot  # noqa: E402


def build(output):
    demo = output / "demo"
    demo.mkdir(parents=True, exist_ok=True)
    for filename in ["app.js", "style.css", "mark.svg"]:
        shutil.copyfile(ROOT / "web" / filename, demo / filename)
    html = (ROOT / "web/index.html").read_text()
    html = html.replace(
        '<script defer src="app.js">',
        '<script defer src="data.js"></script><script defer src="preview.js"></script><script defer src="app.js">',
    )
    html = html.replace(
        "<body>",
        """<body>
    <div class="trial"><a href="../">← Leveldesk</a><span>Demo · Reload to reset</span><a href="../#install">Get Leveldesk ↗</a></div>""",
    ).replace("Local · RootBros Gaming", "Browser demo")
    (demo / "index.html").write_text(html, encoding="utf8")
    with (demo / "style.css").open("a", encoding="utf8") as f:
        f.write(
            ".trial{display:flex;gap:10px;justify-content:space-between;align-items:center;background:#c4f879;color:#171a20;padding:10px 3%;font-size:clamp(11px,1.7vw,14px)}.trial a{font-weight:700}.trial a:hover{text-decoration:underline}.trial span{font-size:0.92em}"
        )
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        setup(folder)
        board = dict(snapshot(Desk(folder)), demo=True)
        project = inspect_project(ROOT / "demo")
        project["name"] = "Ember Run"
        project["commits"] = []
        (demo / "data.js").write_text(
            "window.sampleBoard="
            + json.dumps(board)
            + ";\nwindow.sampleProject="
            + json.dumps(project)
            + ";\n",
            encoding="utf8",
        )
        shutil.copytree(folder / "media", demo / "media", dirs_exist_ok=True)
    shutil.copyfile(ROOT / "site/preview.js", demo / "preview.js")
    for name in ["index.html", "landing.css", "launch.js"]:
        shutil.copyfile(ROOT / "site" / name, output / name)
    for src in [
        "web/mark.svg",
        "demo/crossing.mp4",
        "docs/proof.mp4",
        "docs/games.mp4",
        "demo/scene0.png",
        "docs/share.png",
    ]:
        p = ROOT / src
        if p.exists():
            shutil.copyfile(p, output / p.name)
    (output / ".nojekyll").touch()


if __name__ == "__main__":
    build(ROOT / "dist/public")
