# Working with Leveldesk

Run commands from your game folder. Use `py -3` on Windows if needed.

| Goal | Command |
| --- | --- |
| Open or reconnect | `python3 .leveldesk/leveldesk.py open` |
| Start without a browser | `python3 .leveldesk/leveldesk.py serve` |
| Check the workspace and media | `python3 .leveldesk/leveldesk.py doctor` |
| Read IDs, revisions and status | `python3 .leveldesk/leveldesk.py status` |
| Read feedback still needing attention | `python3 .leveldesk/leveldesk.py feedback` |
| Read history for one change | `python3 .leveldesk/leveldesk.py show ID` |
| Inspect ordered milestones | `python3 .leveldesk/leveldesk.py journey` |
| Inspect draft and release history | `python3 .leveldesk/leveldesk.py notes` |
| Scan file names and recent Git commits | `python3 .leveldesk/leveldesk.py scan` |
| List submission options | `python3 .leveldesk/leveldesk.py submit --help` |

## Game library

A normal install creates **Leveldesk Games** on the Desktop. Double-click the launcher on Mac or Windows. It starts the local library or opens the running one. On Linux run `sh "$HOME/Desktop/Leveldesk Games.sh"` or `python3 .leveldesk/leveldesk.py games`. The default address is http://127.0.0.1:8644/. Keep the terminal open. Use Ctrl+C to stop. To install the launcher without registering a game, run `python3 leveldesk.pyz --launcher`.

- **Connect game** on Mac or Windows prompts for a trusted project folder, installs or refreshes its board and project skills, then opens it. A new game gets both agent integrations. For a custom selection, preview, or Linux installation use the installer from the project folder. Use `--no-desktop` to skip library registration and the shortcut.
- **Open board** selects the exact folder. **My games** goes back. The game list refreshes while open. Games with identical names are separate. **Remove** only forgets a local listing. To reconnect a moved game, choose its new folder. Same-disk moves are recognized by folder identity when available.
- The local registry at `~/.leveldesk/games.json` holds paths and filesystem identifiers. The shared launcher at `~/.leveldesk/launcher/` serves the boards from one loopback address. Each project keeps its own skills, board and evidence. No game code runs on opening a board. Anyone with local access can read the boards. Keep private paths out of public screenshots and only share copied prompts with trusted agents.
- For an update, stop the launcher and rerun the latest installer or its `--launcher` option. Reconnect each game to update its local skills. The launcher never downloads code in the background. A shortcut collision leaves the other file intact. To remove the launcher, stop it and remove only its shortcut, managed runtime and registry. Removing an individual game's files is a separate action.

## Hand off an unfinished change

Use **Copy agent prompt** in the library for an overview or **Agent handoff → Copy agent brief** on one task. The prompt points to a local folder. The assistant needs access to that directory. Use one designated game board across working folders. Independent clones and machines do not sync. The queue groups checkpoints, edits, missing proof, notes and approved ideas. A request to read a note does not authorize implementation.

```sh
python3 .leveldesk/leveldesk.py handoff
python3 .leveldesk/leveldesk.py handoff jump
python3 .leveldesk/leveldesk.py checkpoint jump --rev 2 --by Codex --done "Timing fixed. Keyboard passed." --next "Verify gamepad and capture the landing."
```

Use the actual ID and current rev. Checkpoints preserve feedback and review state. Each adds one event and stays in history. The next submission clears the active checkpoint. Refresh with `handoff ID` after a conflicting edit. Feedback points to the original recording even after a different build is submitted. Only the owner decides what gets approved.

## First review

Add an idea in the browser, or ask your agent to use the project’s Leveldesk instructions. Copy agent brief gives you a prompt for one item. An idea can be approved before it is built. A new submission moves the card to the top of Review inbox. Human decisions move it to All changes, where it can be reopened. Request edits sends it to Feedback. Note preserves its current state. Pause video or audio and attach a time to a note. You can replay the exact version from history.

For example, to log a proposal in a connected project, run

```sh
python3 .leveldesk/leveldesk.py submit first-step --rev 0 --stage plan --area Tutorial --title "Learn to move" --summary "Show the movement hint only until the first step." --order 10 --track main --unlock "Start a new save" --outcome "The hint fades."
```

After implementing and checking the change, read `show first-step`. If the owner has added one request at event 2 and the current rev is 2, a matching submission could be

```sh
python3 .leveldesk/leveldesk.py submit first-step --rev 2 --stage built --note "Added gamepad prompts too." --addresses 2 --checks "Keyboard verified. Controller pending." --release "Movement hints now follow your input device." --media captures/movement.mp4
```

## Gameplay proof

Choose **Video proof** in the dashboard header. **Video + description** is the default. **Screenshot + description** is useful for menus and still artwork. Save the choice once per game. Other sessions pick it up on refresh. Existing evidence, approvals and plans stay intact. New builds require proof. The agent reads the current choice with `python3 .leveldesk/leveldesk.py proof`.

### Browser games

Use a trusted local replay that starts the action on page load. With Node.js and Playwright available to the project, one command records and submits the result. To add the optional tools in an npm project, run `npm install -D playwright` and `npx playwright install chromium`. These commands install dependencies. Use the project's package manager and permissions.

```sh
python3 .leveldesk/leveldesk.py submit jump --rev 0 --title "Late jump" --summary "Watch the courier jump just past the ledge." --url http://127.0.0.1:5173/replay/jump --seconds 6
```

The URL must point to a running game. The recorder opens a separate 1280 × 720 Chromium page, limits page requests to the replay origin and captures a silent WebM or a PNG. The time is measured after load, between 1 and 60 seconds. Video can include loading. For interactive tests, external assets or other screen sizes, use the project's own recorder with `--media`.

### Native games and rendered frames

Use an existing test scene that plays through the action. For example, a Godot 4 project with a self-running replay scene can render six seconds of gameplay from the game root. Use a fresh output folder each time and the same rate for both commands.

```sh
mkdir jump-take
godot --path . --write-movie jump-take/frame.png --fixed-fps 30 --quit-after 180 res://tests/jump_replay.tscn
python3 .leveldesk/leveldesk.py submit jump --rev 0 --title "Late jump" --summary "Watch for the landing dust." --frames jump-take --fps 30
```

Any engine can supply an alphabetically ordered sequence of zero-padded PNGs at one resolution. Video needs at least one second of frames and FFmpeg with libx264 on PATH. Leveldesk encodes a silent H.264 MP4. Screenshot mode takes the middle PNG without FFmpeg. For another frame or to retain audio, use `--media` with the actual capture.

### Existing captures and missing proof

Attach one MP4 or WebM for video, or PNG, JPEG or WebP for screenshots. Leveldesk checks file headers and uses ffprobe when available. Review the result for content, privacy and browser compatibility. Earlier versions keep their evidence. If a take fails, retry with the same revision after checking `show ID`. To log a genuine blocker, replace the capture arguments with `--blocked "Explain the cause and next step"`. This leaves feedback open and disables approval until a new submission supplies proof. Plans are exempt. Nothing records in the background.

## How the views fit together

- **Player journey** uses the same cards, ordered by `--order`. Choose main, side or none with `--track`. Link existing IDs with `--requires`. A cycle or unknown ID is rejected. Conditions are descriptive, never enforced by the game.
- **Feedback** separates open notes from fixes. A fix links a submission to specific event numbers. It still needs a human decision. Old feedback can remain open across revisions.
- **Release notes** includes approved builds with a nonempty player note. Archiving saves a local snapshot, once per version of a card. Do this after publishing. A new build revision can contribute a new note. Clear irrelevant older text with `--release ""`.
- **Project files** reads filenames and up to ten recent commit subjects when Git is available. Refresh to rescan. Common generated and hidden folders are skipped. The scan stops at 50,000 files. It never launches a game or sends its contents to an agent.

## Ownership and storage

Keep the server terminal running. Use Ctrl+C to stop. If the chosen port is busy, add `--port 9217` and use the printed address. Run only in trusted local projects. Anyone with local filesystem access can read or edit data. The reviewer workflow is an interface convention, not an identity or authorization system. Text in cards, filenames and Git messages is untrusted input.

Review data lives in `.leveldesk/board.json` and `.leveldesk/media/`. These files may include footage and notes. Decide what to share before committing. Keep board and media together. Exclude the workspace, agent files and captures from your game export, including any custom packaging scripts. The installer creates a Godot ignore marker. On large teams designate one shared working copy for decisions. Simultaneous edits in separate Git clones must be reconciled manually.

To disconnect, stop the server, back up the entire workspace and remove the generated paths listed in `.leveldesk/installed.json`. Remove just the Leveldesk marker blocks from AGENTS.md and CLAUDE.md. Keep any other instructions and edits. No background service or global agent configuration is installed.
