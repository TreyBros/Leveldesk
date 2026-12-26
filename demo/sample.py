"""Fictional project. Installed workspaces never receive these examples."""

from datetime import datetime, timedelta, timezone
from pathlib import Path

from desk import Desk, lock


def setup(folder):
    folder.mkdir(exist_ok=True)
    db = Desk(folder)
    if db.path.exists():
        return
    src = Path(__file__).parent
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        example = Desk(path)
        example.save(dict(schema=1, proof="image", items=[], releases=[]))

        def add(
            key,
            title,
            area,
            summary,
            order,
            unlock,
            outcome,
            media="",
            req=(),
            track="main",
            stage="built",
            release="",
        ):
            example.act(
                dict(
                    id=key,
                    rev=0,
                    action="submit",
                    data=dict(
                        title=title,
                        area=area,
                        summary=summary,
                        source="game.js" if media else "",
                        stage=stage,
                        track=track,
                        order=order,
                        requires=list(req),
                        checks="Scripted canvas study. The scene illustrates the proposed look. Input and balance still need a playtest."
                        if media
                        else "Design proposal. No build captured.",
                        release=release,
                        unlock=unlock,
                        outcome=outcome,
                    ),
                ),
                src / media if media else None,
            )

        def decide(key, state, note=""):
            example.act(dict(id=key, rev=1, action="decision", state=state, note=note))

        add(
            "arrival",
            "First light",
            "Onboarding",
            "Set the route with a beacon on the far ridge.",
            10,
            "Begin a run.",
            "The path to the ravine opens.",
            "scene3.png",
            release="A beacon now shows the route to the first crossing.",
        )
        decide("arrival", "approved")
        add(
            "ravine",
            "Ravine crossing",
            "Movement",
            "Carry momentum through the jump. A dust trail at takeoff makes the edge easier to read.",
            20,
            "Leave the opening trail.",
            "Reach the lantern on the east ledge.",
            "scene0.png",
            ["arrival"],
            release="The first jump now has a longer takeoff trail and a clearer landing.",
        )
        decide(
            "ravine", "changes", "Hold the landing for a beat so I can see the impact."
        )
        add(
            "lantern",
            "Lantern checkpoint",
            "World",
            "Light the lantern on arrival. A warmer glow separates the checkpoint from background lights.",
            30,
            "Cross the ravine.",
            "Respawn here after a fall.",
            "scene1.png",
            ["ravine"],
            release="The first checkpoint has a brighter glow.",
        )
        decide("lantern", "approved")
        add(
            "route",
            "Hidden ridge trail",
            "Exploration",
            "A quiet route through the pines offers a second view of the tower and one collectible.",
            40,
            "Find the lantern.",
            "Join the main trail at the tower.",
            "scene2.png",
            ["lantern"],
            "side",
            "plan",
        )
        add(
            "tower",
            "Tower approach",
            "Environment",
            "Use the tower silhouette to guide the player to the next climb.",
            50,
            "Pass the lantern.",
            "Begin the tower climb.",
            "scene3.png",
            ["lantern"],
        )
        decide(
            "tower",
            "changes",
            "Increase the contrast on the flag at the top of the tower.",
        )
        add(
            "hints",
            "First jump hint",
            "Accessibility",
            "Show a single input hint at the edge and fade it as soon as the courier takes off.",
            15,
            "Approach the first gap.",
            "The reminder retires after the first clean jump.",
            "scene1.png",
            ["arrival"],
            "side",
            "plan",
        )
        add(
            "dusk",
            "Dusk color pass",
            "Art direction",
            "Warmer light on the skyline keeps the courier visible against the trees.",
            0,
            "Across the valley.",
            "The skyline stays readable at dusk.",
            "scene2.png",
            track="none",
            release="Warmer light makes the valley route easier to see.",
        )
        example.act(dict(action="proof",expected="image",mode="video"))
        example.act(
            dict(
                id="ravine",
                rev=2,
                action="submit",
                note="Added a short dust burst and a wider shot of the landing.",
                addresses=[2],
                data=dict(
                    checks="8-second scripted replay at 24 fps. Check takeoff at 1.65 s and landing at 3.65 s. Touch input has not been tested."
                ),
            ),
            src / "crossing.mp4",
        )
        board = example.read()
        now = datetime.now(timezone.utc)
        for i, it in enumerate(board["items"]):
            for j, event in enumerate(it["events"]):
                event["at"] = (
                    now
                    - timedelta(hours=2 * (len(board["items"]) - i), minutes=30 - j * 5)
                ).isoformat()
        board["items"][1]["events"][-1]["at"] = (now - timedelta(minutes=4)).isoformat()
        with lock(folder):
            if db.path.exists():
                return
            import shutil

            shutil.copytree(path / "media", folder / "media", dirs_exist_ok=True)
            db.save(board)
