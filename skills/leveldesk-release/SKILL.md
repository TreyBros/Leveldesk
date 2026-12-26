---
name: leveldesk-release
description: Reconcile player-facing changes, open feedback and release notes for a game using Leveldesk. Use when preparing a playtest, checking readiness or drafting a changelog.
---

Run these read-only checks from the game root.

```sh
python3 .leveldesk/leveldesk.py doctor
python3 .leveldesk/leveldesk.py notes
python3 .leveldesk/leveldesk.py status
python3 .leveldesk/leveldesk.py feedback
```

Compare approved built revisions with the intended version and actual source history. The local dashboard knows review status, not which commits shipped. Where Git is available compare the real release range, including changes without cards. Report uncovered work, outstanding feedback, missing proof or device coverage separately. Do not report plans, discarded items or unverified work as shipped.

Draft short player-facing notes using the actual effect. Flag duplicates and stale carried-forward notes. A corrected note requires a new submission with the current revision, clear rationale, relevant evidence and human review. Keep technical checks separate. The owner can copy and archive the draft in Release notes after publication. Preserve previous snapshots. Do not infer permission to change versions, publish, message testers, tag, approve or archive anything from a review decision.
