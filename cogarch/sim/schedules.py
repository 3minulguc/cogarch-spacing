"""Generates the study/test schedules shared by every model.

Time is in seconds since day 0, 09:00. Both conditions give every item the same
number of study repetitions (REPS = 8), so only their distribution in time differs.

massed : all 8 repetitions on day 6 in one evening session ("the night before").
spaced : 2 repetitions on each of days 0, 2, 4, 6.
tests  : no feedback. "exam_day7" is 12 hours after each item's last study (day 7, from
         09:00); "retention_7d", "_14d", "_21d" and "_28d" are exactly 7, 14, 21 and 28
         days after it.

The last block of every session starts at 21:00 whatever its length, and tests follow
the item order of the final study block. So the gap between an item's last study and
each test is identical for every item in every condition.
"""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

from cogarch.core import DAY, HOUR, Event, Item

ROOT = Path(__file__).resolve().parents[2]
ITEMS_FILE = ROOT / "data" / "items.csv"
SCHEDULE_DIR = ROOT / "schedules"

REPS = 8
CARD_SECONDS = 30.0          # time between two consecutive cards in a session
LAST_BLOCK_START = 12 * HOUR  # 21:00 relative to the 09:00 origin
TESTS = [(12 * HOUR, "exam_day7"), (7 * DAY, "retention_7d"),  # delay after last study
         (14 * DAY, "retention_14d"), (21 * DAY, "retention_21d"),
         (28 * DAY, "retention_28d")]

# condition name -> list of (day, repetitions of every item in that session)
CONDITIONS: dict[str, list[tuple[int, int]]] = {
    "massed": [(6, 8)],
    "spaced": [(0, 2), (2, 2), (4, 2), (6, 2)],
    "expanding": [(0, 1), (1, 2), (3, 2), (6, 3)],  # optional third condition
}


def load_items(path: str | Path = ITEMS_FILE) -> list[Item]:
    with open(path, encoding="utf-8") as fh:
        return [
            Item(r["item_id"], r["en"], r["tr"], float(r["difficulty"]))
            for r in csv.DictReader(fh)
        ]


def build_schedule(name: str, items: list[Item], seed: int = 0) -> list[Event]:
    """Study sessions interleave items in shuffled blocks: every item is seen once per
    block before any item is seen again. Tests reuse the order of the final study block."""
    if name not in CONDITIONS:
        raise ValueError(f"unknown schedule {name!r}; choose from {sorted(CONDITIONS)}")
    rng = random.Random(seed)
    ids = [it.item_id for it in items]
    events: list[Event] = []
    for day, reps in CONDITIONS[name]:
        block_seconds = len(ids) * CARD_SECONDS
        t = day * DAY + LAST_BLOCK_START - (reps - 1) * block_seconds
        for _ in range(reps):
            block = ids[:]
            rng.shuffle(block)
            for item_id in block:
                events.append(Event(t, "study", item_id, f"day{day}"))
                t += CARD_SECONDS
    last_study = {e.item_id: e.t for e in events}  # events are in time order so far
    for delay, label in TESTS:
        for item_id, t_last in last_study.items():
            events.append(Event(t_last + delay, "test", item_id, label))
    total = sum(r for _, r in CONDITIONS[name])
    assert total == REPS, f"{name} has {total} reps, expected {REPS}"
    return sorted(events, key=lambda e: e.t)


def save_schedule(name: str, events: list[Event], path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    doc = {
        "name": name,
        "items_file": "data/items.csv",
        "events": [
            {"t": e.t, "type": e.type, "item_id": e.item_id, "label": e.label} for e in events
        ],
    }
    Path(path).write_text(json.dumps(doc, indent=1), encoding="utf-8")


def load_schedule(path: str | Path) -> tuple[str, list[Event]]:
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    events = [Event(e["t"], e["type"], e["item_id"], e.get("label", "")) for e in doc["events"]]
    return doc["name"], events


def main() -> None:
    items = load_items()
    for name in CONDITIONS:
        out = SCHEDULE_DIR / f"{name}.json"
        save_schedule(name, build_schedule(name, items), out)
        print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
