# Leveldesk

**A local playtest desk for games built with coding agents.**

Your agent makes a change. You watch the recording, pause on the awkward frame, and request an edit. The agent picks up that exact note and submits a new version on the same card. You can compare both takes before approving the change.

![Leveldesk review inbox with a pixel-art platforming clip, a queue of improvements and review controls](docs/inbox.png)

## Try it in a minute

Download or clone Leveldesk into its own folder beside your game. You need Python 3.9 or newer and a modern browser. No package installation, account or API key is required.

On macOS, double-click **Open Leveldesk.command**. Windows users with the Python launcher can open **Open Leveldesk.cmd**. From a terminal inside Leveldesk, run

```sh
python3 leveldesk.py open
```

Play **Ravine crossing** and pause near 3.65 seconds. Choose **Request edits**, add a note and open **Feedback**. Try **Completed fixes** to find a response from the sample project. This is a scripted demonstration with fictional review history. Only the starter’s local `.playground` changes. Your game starts empty.

## Connect a game

On macOS, double-click **Connect a Game.command** and select the game root. It shows the planned files first. Or run the following command from Leveldesk, replacing the path with a trusted local folder.

```sh
python3 leveldesk.py attach "../My Game"
```

Windows users can substitute `py -3` for `python3`. Add `--dry-run` to see the file list without writing. Use `--no-open` in noninteractive setup. The default includes Codex and Claude Code instructions. Choose `--agents codex`, `--agents claude` or `--agents none` to restrict integration.

Attach installs an independent copy, checks for collisions, identifies common game projects and opens the dashboard on loopback. Keep that terminal open while reviewing. Run `python3 .leveldesk/leveldesk.py open` from the game to reconnect later. You can move or delete the starter after installation.

### Give your agent a first task

Start a fresh agent session in the game root so it reads the new project instructions. Paste this prompt.

> Read the Leveldesk instructions. Trace the first five minutes of my game from the source. Identify three player moments worth testing, put them in play order with their real prerequisites, and submit them as plans. Flag anything you could not verify. Open the dashboard and wait for my feedback before changing the game.

Once you choose a change, ask your agent to build it, test it and attach current evidence on the same ID. When you request edits, use **Copy agent brief** on the card or ask the agent to read open feedback. The dashboard detects submissions while open. The agent runs when you invoke it. Leveldesk does not run an AI service, record your screen, or change game logic by itself.

## What travels with your game

| Component | Purpose |
| --- | --- |
| Review inbox | Watch recordings, inspect proposals, approve, discard or request edits. Decisions leave the inbox. |
| Feedback | Pin a note to a video or audio timestamp. Link fixes to specific comments and preserve older evidence. |
| Player journey | Switch between required and optional paths. See prerequisites, unlock rules, outcomes and reverse links. |
| All changes and Activity | Revisit built work, approved ideas, requests and discarded cards. Reopen a decision without erasing it. |
| Project files | Inspect a local inventory of scenes, code, art, audio and recent Git commit subjects. |
| Release notes | Collect approved player notes, copy the draft and preserve a snapshot for each release. Publishing is separate. |

The scanner recognizes common Godot, Unity, Unreal, GameMaker, Defold, LÖVE and web project markers in the selected root. Other engines use the same workflow with a Custom label. The scanner cannot determine which scenes a player can reach. The developer or agent supplies the journey, checks and evidence.

### Agent skills

- [leveldesk-review](skills/leveldesk-review/SKILL.md) handles ideas, evidence, revisions and feedback receipts.
- [leveldesk-journey](skills/leveldesk-journey/SKILL.md) maps paths, prerequisites, skips and existing saves.
- [leveldesk-release](skills/leveldesk-release/SKILL.md) reconciles approvals, missing tests and release drafts.

Other assistants can read these files directly and use the same [documented CLI](GUIDE.md).

### Files and privacy

The installer creates `.leveldesk/` for the app, board, guide, license, media and installation manifest. It adds three project skills to each selected client’s discovery folder and a marked block to the corresponding AGENTS.md or CLAUDE.md. Existing instructions outside the block are preserved. It leaves global agent settings and Git hooks alone.

The browser talks to a local Python server. App data is stored as readable JSON with a media folder. Your coding assistant can read project files under its own settings. Check footage, tester names and private notes before sharing the repository. Keep the workspace out of game exports. Only connect trusted projects. This is a single-workspace tool, with no hosted accounts or cross-machine synchronization.

For updates, stop the server and rerun attach with the same agent selection. The installer checks managed files for edits before refreshing them and keeps the board and recordings. See the [guide](GUIDE.md) for disconnecting, port selection and the storage model.

## Contributing

Run `python3 -m unittest discover -s tests -v` and `python3 leveldesk.py doctor`. The standard tests run in temporary projects. Optional browser and demo-capture instructions are in [CONTRIBUTING.md](CONTRIBUTING.md).

[MIT license](LICENSE)
