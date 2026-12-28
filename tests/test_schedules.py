from collections import Counter

from cogarch.core import DAY
from cogarch.sim.schedules import (
    CONDITIONS, REPS, SCHEDULE_DIR, TESTS, build_schedule, load_items, load_schedule,
)


def test_forty_items():
    items = load_items()
    assert len(items) == 40
    assert len({it.item_id for it in items}) == 40


def test_equal_study_reps_and_five_tests():
    items = load_items()
    for name in CONDITIONS:
        ev = build_schedule(name, items)
        study = Counter(e.item_id for e in ev if e.type == "study")
        tests = Counter(e.item_id for e in ev if e.type == "test")
        assert set(study.values()) == {REPS}, name
        assert set(tests.values()) == {5}, name


def test_time_ordered_and_tests_after_study():
    ev = build_schedule("massed", load_items())
    ts = [e.t for e in ev]
    assert ts == sorted(ts)
    last_study = max(e.t for e in ev if e.type == "study")
    assert all(e.t > last_study for e in ev if e.type == "test")


def test_same_gap_from_last_study_to_test_in_every_condition():
    items = load_items()
    delays = {label: delay for delay, label in TESTS}
    assert delays["retention_7d"] == 7 * DAY
    assert delays["retention_14d"] == 14 * DAY
    assert delays["retention_21d"] == 21 * DAY
    assert delays["retention_28d"] == 28 * DAY
    for name in CONDITIONS:
        last = {}
        for e in build_schedule(name, items):
            if e.type == "study":
                last[e.item_id] = e.t
            else:
                assert e.t - last[e.item_id] == delays[e.label], (name, e.item_id)


def test_saved_schedules_match_generator():
    for name in CONDITIONS:
        assert load_schedule(SCHEDULE_DIR / f"{name}.json")[1] == build_schedule(name, load_items())
