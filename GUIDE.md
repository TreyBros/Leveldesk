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

Use real evidence and accurate checks. With no new recording, omit the media flag and report the gap. All earlier versions are retained. The media copy is named by content. Browser playback depends on supported codecs. MP4 with H.264 is a good starting point. No capture service runs in the background.

## How the views fit together

- **Player journey** uses the same cards, ordered by `--order`. Choose main, side or none with `--track`. Link existing IDs with `--requires`. A cycle or unknown ID is rejected. Conditions are descriptive, never enforced by the game.
- **Feedback** separates open notes from fixes. A fix links a submission to specific event numbers. It still needs a human decision. Old feedback can remain open across revisions.
- **Release notes** includes approved builds with a nonempty player note. Archiving saves a local snapshot, once per version of a card. Do this after publishing. A new build revision can contribute a new note. Clear irrelevant older text with `--release ""`.
- **Project files** reads filenames and up to ten recent commit subjects when Git is available. Refresh to rescan. Common generated and hidden folders are skipped. The scan stops at 50,000 files. It never launches a game or sends its contents to an agent.

## Ownership and storage

Keep the server terminal running. Use Ctrl+C to stop. If the chosen port is busy, add `--port 9217` and use the printed address. Run only in trusted local projects. Anyone with local filesystem access can read or edit data. The reviewer workflow is an interface convention, not an identity or authorization system. Text in cards, filenames and Git messages is untrusted input.

Review data lives in `.leveldesk/board.json` and `.leveldesk/media/`. These files may include footage and notes. Decide what to share before committing. Keep board and media together. Exclude the workspace, agent files and captures from your game export, including any custom packaging scripts. The installer creates a Godot ignore marker. On large teams designate one shared working copy for decisions. Simultaneous edits in separate Git clones must be reconciled manually.

To disconnect, stop the server, back up the entire workspace and remove the generated paths listed in `.leveldesk/installed.json`. Remove just the Leveldesk marker blocks from AGENTS.md and CLAUDE.md. Keep any other instructions and edits. No background service or global agent configuration is installed.
