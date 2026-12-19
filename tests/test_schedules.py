from collections import Counter

from cogarch.sim.schedules import CONDITIONS, REPS, build_schedule, load_items


def test_forty_items():
    items = load_items()
    assert len(items) == 40
    assert len({it.item_id for it in items}) == 40


def test_equal_study_reps_and_two_tests():
    items = load_items()
    for name in CONDITIONS:
        ev = build_schedule(name, items)
        study = Counter(e.item_id for e in ev if e.type == "study")
        tests = Counter(e.item_id for e in ev if e.type == "test")
        assert set(study.values()) == {REPS}, name
        assert set(tests.values()) == {2}, name


def test_time_ordered_and_tests_after_study():
    ev = build_schedule("massed", load_items())
    ts = [e.t for e in ev]
    assert ts == sorted(ts)
    last_study = max(e.t for e in ev if e.type == "study")
    assert all(e.t > last_study for e in ev if e.type == "test")
