# Contributing to Leveldesk

Keep the installed runtime dependency-free. Separate engine adapters, examples and optional tools from the files installed by connect.py. Preserve existing review history and fail clearly on mixed or invalid data. Never add private projects, credentials, external trackers or real playtester information to test fixtures.

## Test a change

From a clone, run the following checks.

```sh
python3 -m unittest discover -s tests -v
python3 leveldesk.py doctor
```

The optional browser integration check uses Node.js, Playwright and a local Chrome installation. To keep dependencies outside this repository on macOS or Linux, run

```sh
tools_dir="$(mktemp -d)"
npm install --prefix "$tools_dir" playwright
NODE_PATH="$tools_dir/node_modules" node tests/browser.cjs
```

The browser test installs Leveldesk into a temporary Unreal-style folder and uses real HTTP, a CLI submission, live refresh, video playback, timed feedback, archive actions and several screen widths. It closes its temporary server afterward. It does not require a real engine.

## Example and packaging

The demo is a small original canvas animation. Open demo/index.html to see it. Space pauses playback and R restarts it. To regenerate the bundled sample footage and stills, use the same Node environment with ffmpeg available and run `NODE_PATH="$tools_dir/node_modules" node demo/record.cjs`. The sample is seeded on the first run. For a fresh local demo, stop the server and move the ignored .playground folder aside.

The Python server uses the standard library. The board stores a log per ID and immutable media copies. A review’s event count protects against concurrent writes. The submission version increases only for new takes. Tests should cover both numbers whenever decisions or feedback change. Keep the human’s decision separate from an agent reporting a fix.

When reporting a bug, include the OS, Python version, exact command, expected behavior and a minimal synthetic example. Redact screenshots and logs before sharing them.
