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
python3 tools/package.py
"$tools_dir/node_modules/.bin/playwright" install chromium
NODE_PATH="$tools_dir/node_modules" node tests/capture.cjs
NODE_PATH="$tools_dir/node_modules" node tests/games.cjs
```

The browser test installs Leveldesk into a temporary Unreal-style folder and uses real HTTP, a CLI submission, live refresh, video playback, timed feedback, archive actions and several screen widths. It closes its temporary server afterward. It does not require a real engine.

## Example and packaging

The demo is a small original canvas animation. Open demo/index.html to see it. Space pauses playback and R restarts it. To regenerate the bundled sample footage and stills, use the same Node environment with ffmpeg available and run `NODE_PATH="$tools_dir/node_modules" node demo/record.cjs`. The sample is seeded on the first run. For a fresh local demo, stop the server and move the ignored .playground folder aside.

The Python server uses the standard library. The board stores a log per ID and immutable media copies. A review’s event count protects against concurrent writes. The submission version increases only for new takes. Tests should cover both numbers whenever decisions or feedback change. Keep the human’s decision separate from an agent reporting a fix.

When reporting a bug, include the OS, Python version, exact command, expected behavior and a minimal synthetic example. Redact screenshots and logs before sharing them.

## Installer and public demo

Run `python3 tools/package.py` to build the standalone Python installer in dist and print its checksum. Run `python3 tools/site.py`, then `python3 -m http.server 8915 --bind 127.0.0.1 -d dist/public` to preview the website. The hosted demo uses only the fictional example with in-memory decisions. Test both the installed app and that browser flow if you change either data model. GitHub Pages deploys changes to the demo from main. To refresh it manually, run the Publish demo workflow against main. Release tags are outside the deployment policy.

The dashboard has no analytics client. Maintainers can run `python3 tools/reach.py --traffic` with an authenticated GitHub CLI to see [release asset downloads](https://docs.github.com/en/rest/releases/assets) and [recent repository traffic](https://docs.github.com/en/rest/metrics/traffic). The installer and full ZIP counts can overlap. Git clones and automatic source archives do not enter the asset total.
