import csv

import pytest

from cogarch.sim.schedules import ITEMS_FILE, load_items


def test_items_match_published_norms():
    with open(ITEMS_FILE.with_name("items_norms.csv"), encoding="utf-8") as fh:
        norms = list(csv.DictReader(fh))
    items = load_items()
    assert [(i.item_id, i.en, i.tr) for i in items] == [
        (n["item_id"], n["en"], n["tr"]) for n in norms
    ]
    for item, n in zip(items, norms):
        assert item.difficulty == pytest.approx(float(n["difficulty"]))
        assert 1 <= float(n["tr_aoa_1to7"]) <= 7
        assert 8 <= float(n["en_aoa_years"]) <= 25


def test_items_are_unique_and_cover_the_difficulty_range():
    items = load_items()
    assert len({i.en for i in items}) == len({i.tr for i in items}) == 40
    difficulty = [i.difficulty for i in items]
    assert difficulty == sorted(difficulty)
    assert 0 <= difficulty[0] < 0.1 and 0.8 < difficulty[-1] <= 1
