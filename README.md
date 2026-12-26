<p align="center">
  <a href="https://treybros.github.io/Leveldesk/"><img src="docs/banner.png" width="100%" alt="Leveldesk · Playtest with your coding agent · RootBros Gaming"></a>
</p>

<p align="center">
  <strong><a href="https://treybros.github.io/Leveldesk/demo/">Try the live demo</a></strong> &nbsp; · &nbsp;
  <strong><a href="https://github.com/TreyBros/Leveldesk/releases/latest/download/leveldesk.pyz">Download the installer</a></strong> &nbsp; · &nbsp;
  <a href="#install">Set up with your agent</a> &nbsp; · &nbsp;
  <a href="GUIDE.md">Field guide</a>
</p>

<p align="center">
  <a href="https://github.com/TreyBros/Leveldesk/actions/workflows/checks.yml"><img alt="Starter checks" src="https://github.com/TreyBros/Leveldesk/actions/workflows/checks.yml/badge.svg"></a>
  <a href="https://github.com/TreyBros/Leveldesk/releases"><img alt="GitHub release downloads" src="https://img.shields.io/github/downloads/TreyBros/Leveldesk/total?color=c4f879&amp;label=release%20downloads"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-c4f879"></a>
</p>

# Leveldesk

**A local playtest dashboard for game developers working with AI coding agents.** Watch a gameplay clip, pin feedback to a timestamp and compare the next take. Each change keeps its recordings, decisions and test results together, even when you switch agents.

## The jump passes every test. It still feels wrong.

Try [Ravine crossing](https://treybros.github.io/Leveldesk/demo/#inbox/ravine). Pause as the courier lands, choose **Request edits**, and type *“Hold the landing for a beat.”* Open Feedback and click the timestamp. You’re back at the exact moment you meant.

[![A playtest in Leveldesk. The reviewer pauses a jump at 3.7 seconds, requests an edit and finds the time-stamped note in Feedback.](docs/review.gif)](https://treybros.github.io/Leveldesk/demo/#inbox/ravine)

[Open the full-size screenshot](docs/inbox.png) · [Play the sample clip](https://treybros.github.io/Leveldesk/crossing.mp4) · The browser demo resets on reload. No sign-in.

## One Desktop launcher for all your games

Open **Leveldesk Games** on your Desktop. Pick a project by name or folder, see what needs review and jump into the right board. On Mac and Windows **Connect game** opens a folder picker. Running the installer in another game also adds it to the library.

**Switching coding assistants?** Open **Agent handoff**, choose a task and click **Copy agent brief**. Paste it into the next agent with access to the same game folder. It can read the current revision, unfinished work, dependencies and timestamped notes linked to their original clips. Checkpoints keep a place between sessions without creating a new build.

[Watch the Desktop walkthrough](https://treybros.github.io/Leveldesk/games.mp4) · [See the game library](docs/games.png) · [Try the handoff queue](https://treybros.github.io/Leveldesk/demo/#handoff) · [Setup and privacy](GUIDE.md#game-library)

## Get gameplay proof with each change

**[Watch the 19-second walkthrough](https://treybros.github.io/Leveldesk/proof.mp4)** · [Try the setting](https://treybros.github.io/Leveldesk/demo/#inbox/ravine) · [Capture setup](GUIDE.md#gameplay-proof)

Click **Video proof** at the top of the board. Your choice applies to future builds and revisions in that game.

| Choose | What your agent brings back |
| --- | --- |
| **Video + description** · default | A gameplay clip you can pause and annotate at the exact moment something feels off |
| **Screenshot + description** | A focused still and a plain-language explanation of what changed |

Leveldesk can record a local web replay with Playwright, turn engine-rendered PNGs into an MP4 with FFmpeg, or use an existing test recording. If capture is blocked, the board shows why and waits for evidence before allowing approval. Ideas are still easy to log with text alone.

## Install

### Paste this into Codex or Claude Code

Open your game project and copy this prompt.

```text
Set up Leveldesk in this game using https://github.com/TreyBros/Leveldesk/blob/main/INSTALL.md.
Preview the changes, preserve existing instructions, install the project skills and run doctor.
Check the proof setting and identify how to record this game. Propose my first playtest. Open the board and leave approvals to me.
```

### Or download one file

Get **[leveldesk.pyz](https://github.com/TreyBros/Leveldesk/releases/latest/download/leveldesk.pyz)** and run one command from your game folder. You need Python 3.9+ and a browser. The dashboard needs no additional packages. Automatic capture tools depend on your game.

**macOS or Linux**

```sh
python3 ~/Downloads/leveldesk.pyz .
```

**Windows PowerShell**

```powershell
py -3 "$HOME\Downloads\leveldesk.pyz" .
```

That dot means the current folder. Substitute a game path if you prefer. Add `--dry-run` to inspect the file list first. The installer checks for collisions, sets up the workspace, verifies it and opens the dashboard. Add `--no-desktop` to skip the shortcut and local game registry. Restart any existing coding agent session to pick up the new skills.

<details>
<summary><strong>Prefer the full starter, a Mac folder picker or a local demo?</strong></summary>

Download and unpack [Leveldesk.zip](https://github.com/TreyBros/Leveldesk/releases/latest/download/Leveldesk.zip). On macOS, **Connect a Game.command** opens a folder picker. **Open Leveldesk.command** and **Open Leveldesk.cmd** start the demo on macOS and Windows respectively.

From source, run the following commands with the game path adjusted to your project.

```sh
git clone https://github.com/TreyBros/Leveldesk.git
cd Leveldesk
python3 leveldesk.py attach "../My Game"
```

Run `python3 leveldesk.py open` inside the starter to explore a separate demo. Your game gets a clean board. [Installation and upgrades](INSTALL.md)

</details>

## What happens after installation?

| You | Your coding agent | Leveldesk |
| --- | --- | --- |
| Describe a change | Maps the player experience and submits an idea | Puts it in **Review inbox** |
| Ask for a build | Implements it, runs checks and attaches evidence | Preserves each take and its test notes |
| Flag a moment | Reads the timestamp, fixes it and links its response | Moves addressed notes to **Completed fixes** |
| Approve the result | Checks release coverage when asked | Adds the player note to a draft you can archive |

**Player journey** puts levels, tutorials and optional routes in play order. Follow prerequisites in either direction. **Project files** inventories scenes, code, art, audio and recent Git history. **All changes** keeps approved ideas separate from finished builds.

The agent works when you invoke it. The dashboard picks up new revisions while open. Capture runs only on request from the CLI and never records your desktop or microphone. [Upgrade an existing project](INSTALL.md) by rerunning the latest installer with the same agent selection after stopping the dashboard.

## Bring your own engine

The installer recognizes project markers for Godot, Unity, Unreal, GameMaker, Defold, LÖVE and web games. Other projects use the same review workflow with a Custom label. Engine detection reads local files. It does not install an engine plugin.

| Project skill | Ask your agent |
| --- | --- |
| [Review](skills/leveldesk-review/SKILL.md) | “Read my feedback and show the fix on the same card.” |
| [Journey](skills/leveldesk-journey/SKILL.md) | “Walk through the tutorial and find anything a new player can’t unlock yet.” |
| [Release](skills/leveldesk-release/SKILL.md) | “Compare the approved changes with the release branch. What did we miss?” |

Other tools can use the [same CLI](GUIDE.md). To reopen the dashboard later, run `python3 .leveldesk/leveldesk.py open` from the game.

## What stays on your machine?

The app runs on loopback. Review data lives in `.leveldesk/board.json` and `.leveldesk/media/`. The installer adds marked instructions to AGENTS.md and CLAUDE.md and skills under `.agents/` and `.claude/` for selected clients. Your game list and shared launcher live under `~/.leveldesk`. Global agent configuration and Git hooks stay untouched.

Review private notes and footage before committing or sharing. Keep the workspace out of exported games. Your agent’s own data settings still apply. Leveldesk has no usage telemetry or hosted sync. The download badge counts GitHub release files, which can include repeat downloads.

## From RootBros Gaming

I’m [Trey](https://github.com/TreyBros), an AI engineer with a passion for gaming. When I’m building a game, the question I keep coming back to is *“How does that feel when I play it?”* A passing test can tell me a jump works. Watching the landing helps me decide whether it feels right. I built Leveldesk to keep that decision in the developer’s hands.

**Leveldesk is an open-source tool from RootBros Gaming.** If it helps you ship a better game, star the project or [tell us what you’re building](https://github.com/TreyBros/Leveldesk/discussions). A short clip of a problem you solved would make our day.

[Contribute](CONTRIBUTING.md) · [Report an issue](https://github.com/TreyBros/Leveldesk/issues/new) · [MIT license](LICENSE)
