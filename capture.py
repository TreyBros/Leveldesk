"""Opt-in local gameplay capture for one submission at a time."""

import json
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

FORMATS = {"video": (".mp4", ".webm"), "image": (".png", ".jpg", ".jpeg", ".webp")}


def check_media(path, mode):
    ext = path.suffix.lower()
    if ext not in FORMATS[mode]:
        raise ValueError(
            f"Project requires {mode} proof. Use " + " or ".join(FORMATS[mode])
        )
    with path.open("rb") as f:
        header = f.read(32)
    if (
        len(header) < 32
        or not {
            ".png": header.startswith(b"\x89PNG\r\n\x1a\n"),
            ".jpg": header.startswith(b"\xff\xd8\xff"),
            ".jpeg": header.startswith(b"\xff\xd8\xff"),
            ".webp": header[:4] == b"RIFF" and header[8:12] == b"WEBP",
            ".mp4": header[4:8] == b"ftyp",
            ".webm": header[:4] == b"\x1aE\xdf\xa3",
        }[ext]
    ):
        raise ValueError("File contents do not match the proof format")
    if shutil.which("ffprobe"):
        streams = run(
            [
                "ffprobe",
                "-v",
                "error",
                "-protocol_whitelist",
                "file",
                "-select_streams",
                "V:0",
                "-show_entries",
                "stream=width,height",
                "-of",
                "json",
                str(path.resolve()),
            ]
        )
        if not any(
            s.get("width") and s.get("height")
            for s in json.loads(streams).get("streams", [])
        ):
            raise ValueError("Proof has no readable visual stream")


def run(cmd):
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, errors="replace", timeout=120
        )
    except subprocess.TimeoutExpired:
        raise ValueError("Capture timed out. Check the replay and try again.") from None
    if result.returncode:
        raise ValueError(result.stderr.strip()[:900] or "Capture failed")
    return result.stdout


def frames(folder, mode, fps, work):
    if not folder.is_dir() or not 1 <= fps <= 120:
        raise ValueError("Supply a rendered frame folder and --fps from 1 to 120")
    paths = sorted(
        p
        for p in folder.iterdir()
        if p.is_file() and not p.is_symlink() and p.suffix.lower() == ".png"
    )
    if not paths:
        raise ValueError("No PNG frames found")
    if mode == "image":
        return paths[len(paths) // 2]
    if not shutil.which("ffmpeg"):
        raise ValueError(
            "Install FFmpeg with libx264 or supply a real recording with --media"
        )
    if len(paths) < fps:
        raise ValueError("Render at least one second of gameplay")
    out = work / "take.mp4"
    # Feed the sequence directly. File names are never interpolated into a command.
    with (work / "frames.pngs").open("w+b") as pipe:
        changed = False
        first = paths[0].read_bytes()
        for path in paths:
            frame = path.read_bytes()
            changed |= frame != first
            pipe.write(frame)
        if not changed:
            raise ValueError("All frames are identical. Record the action in motion.")
        pipe.seek(0)
        try:
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-xerror",
                    "-f",
                    "image2pipe",
                    "-framerate",
                    str(fps),
                    "-c:v",
                    "png",
                    "-i",
                    "pipe:0",
                    "-vf",
                    "pad=ceil(iw/2)*2:ceil(ih/2)*2",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    "-movflags",
                    "+faststart",
                    str(out),
                ],
                stdin=pipe,
                check=True,
                timeout=180,
            )
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError):
            raise ValueError(
                "Could not encode frames. Check PNGs and FFmpeg with libx264."
            ) from None
    return out


def capture(args, mode, work):
    if args.url is not None:
        url = urlsplit(args.url)
        if (
            url.scheme not in ("http", "https")
            or url.hostname not in ("localhost", "127.0.0.1", "::1")
            or url.username is not None
            or "\\" in args.url
        ):
            raise ValueError("Provide a trusted localhost game replay URL")
        if not 1 <= args.seconds <= 60:
            raise ValueError("Use --seconds between 1 and 60")
        if not shutil.which("node"):
            raise ValueError("Web capture needs Node and Playwright. See GUIDE.md.")
        run(
            [
                "node",
                str(Path(__file__).with_name("record.cjs")),
                args.url,
                mode,
                str(args.seconds),
                str(work),
            ]
        )
        return work / ("take.webm" if mode == "video" else "take.png")
    if args.frames:
        return frames(args.frames, mode, args.fps, work)
    return args.media
