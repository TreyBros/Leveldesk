# Leveldesk starter

When asked to connect this starter to a game, use the specified local game root. If the target is ambiguous, ask which folder. Run `python3 leveldesk.py attach "/path/to/game" --dry-run` here, check the paths and use the same command without the dry-run flag to install. Long-running sessions can use `--no-open` followed by `python3 .leveldesk/leveldesk.py open` from the game folder. Verify with `python3 .leveldesk/leveldesk.py doctor`. Follow the game’s own instructions from there. A request to demonstrate the starter uses `python3 leveldesk.py open` here and needs no game changes.

For development of Leveldesk itself, keep game-specific material in the sample only. Do not copy demo records to a connected project. Preserve old board data, revision checks and human review decisions. Run `python3 -m unittest discover -s tests -v` and `python3 leveldesk.py doctor`. Use temporary projects for writes. See CONTRIBUTING.md for optional browser coverage.
