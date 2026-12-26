"""Entry point inside leveldesk.pyz. Supports a path or a folder picker."""

import subprocess
import sys
import tempfile
import zipfile


def pick():
    if sys.platform == "darwin":
        answer = subprocess.run(
            [
                "osascript",
                "-e",
                'POSIX path of (choose folder with prompt "Connect a game to Leveldesk")',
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
                "$f.Description = 'Connect a game to Leveldesk'\n"
                "if ($f.ShowDialog() -eq 'OK') { $f.SelectedPath }",
            ],
            capture_output=True,
            text=True,
        )
        return answer.stdout.strip()
    return input("Path to your game folder (blank to cancel): ").strip()


def main():
    args = sys.argv[1:]
    if not args:
        folder = pick()
        if not folder:
            return 0
        args = [folder]
    with tempfile.TemporaryDirectory(prefix="leveldesk-") as tmp:
        with zipfile.ZipFile(sys.argv[0]) as kit:
            kit.extractall(tmp)
        return subprocess.call(
            [
                sys.executable,
                "-I",
                "-c",
                "import runpy,sys;sys.path.insert(0,sys.argv.pop(1));runpy.run_module('leveldesk',run_name='__main__')",
                tmp,
                "attach",
                *args,
            ]
        )


if __name__ == "__main__":
    sys.exit(main())
