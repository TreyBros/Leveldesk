# Connect this game to Leveldesk

Use the existing game directory. If you are helping someone else, ask which game only when the active project is ambiguous. Install into trusted projects. Keep the starter, generated footage and local instructions out of packaged games.

1. Download [leveldesk.pyz](https://github.com/TreyBros/Leveldesk/releases/latest/download/leveldesk.pyz) to a temporary folder. Compare its SHA-256 with the [published release](https://github.com/TreyBros/Leveldesk/releases/latest). A Python zipapp is a ZIP of readable source files. For a source checkout use `python3 leveldesk.py attach /path/to/game` instead.
2. From the game root, preview the file list with `python3 /path/to/leveldesk.pyz . --dry-run`. On Windows use `py -3`. Use the same agent selection throughout. The default is both Codex and Claude Code. Optional flags are `--agents codex`, `--agents claude` and `--agents none`.
3. If the preview reports conflicts, keep the existing work intact and reconcile those paths. Otherwise run `python3 /path/to/leveldesk.pyz . --no-open`. This adds the dashboard, a guide, its review database and the selected local agent integrations. It does not install packages or change global settings.
4. Verify with `python3 .leveldesk/leveldesk.py doctor`. Inspect `python3 .leveldesk/leveldesk.py scan` and `python3 .leveldesk/leveldesk.py status`. Use the game’s own project rules and the new skills. If discovery needs a session restart, read the installed files in `.leveldesk/skills/` directly.
5. Run `python3 .leveldesk/leveldesk.py proof`. Find a safe replay, test harness or engine recorder. Report any missing dependencies. Follow [Gameplay proof](GUIDE.md#gameplay-proof) for each visible build or fix. The owner can switch formats from the dashboard.
6. Start `python3 .leveldesk/leveldesk.py open` as a long-running local process. Use the printed URL. If the owner asked for an initial playtest plan, read the actual source. Submit a plan for the first playable moment, with prerequisites and any unknowns. Reuse existing IDs and do not fabricate test results, footage or approvals.

The installer can be deleted afterward. For updates, back up the workspace, stop the server and repeat these steps using the same client selection. Check [the guide](GUIDE.md) before sharing or disconnecting a workspace.
