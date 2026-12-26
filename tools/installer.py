"""Entry point inside leveldesk.pyz. Supports a path or a folder picker."""

import subprocess
import sys
import tempfile
import zipfile


def main():
    args = sys.argv[1:]
    if not args:
        from games import pick

        folder = pick()
        if not folder:
            return 0
        args = [folder]
    launcher = args == ["--launcher"]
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
                *(["launcher"] if launcher else ["attach", *args]),
            ]
        )


if __name__ == "__main__":
    sys.exit(main())
