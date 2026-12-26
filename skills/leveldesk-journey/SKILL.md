---
name: leveldesk-journey
description: Map or update a game's progression in Leveldesk when a tutorial, level, encounter, quest, branch, prerequisite or player unlock changes. Use for story audits or first-run walkthroughs.
---

Run `python3 .leveldesk/leveldesk.py journey` and `python3 .leveldesk/leveldesk.py status` from the game root. Reuse the review ID. Read the implementation, including data files and flags, before asserting what is available. Avoid inventing missions from filenames. Where intent and behavior diverge, label the discrepancy.

Use `main` for required milestones, `side` for optional paths and `none` for unrelated changes. Order is a display index. Leave gaps such as 10, 20, 30. List required card IDs only in `--requires`. Create predecessors first. Describe alternative conditions, costs, equipment, delays, difficulty, skips, failures and old-save behavior in `--unlock` where relevant. Use `--outcome` for the player-visible result and next step. The dashboard derives reverse links. A required edge is distinct from a suggested next scene.

```sh
python3 .leveldesk/leveldesk.py submit gate --rev 0 --stage plan --title "Open the gate" --area "Act one" --summary "Teach the lever beside the first gate." --track main --order 20 --requires courtyard --unlock "Enter the courtyard. Returning players keep their key." --outcome "The gate opens and reveals the upper path."
```

For existing cards, use the current `--rev` shown by `show ID` and explain changes in `--note`. Supply `--requires` with no IDs to clear prerequisites. For every built scene follow leveldesk-review to capture current gameplay in the project’s chosen format. Include checks, source and player notes as appropriate. Verify a fresh route, an existing save and optional bypasses. Review dependencies on both sides and inspect Main path, Optional and Together in the same dashboard. Run `python3 .leveldesk/leveldesk.py doctor` and report gaps. Never approve your work.
