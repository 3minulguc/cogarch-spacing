import pytest

from cogarch.core import DAY, HOUR, Item
from cogarch.sim.runner import load_model

WORD = Item("w01", "fig", "incir", 0.0)


def learner(study_times, rule="R1", seed=0):
    """A simulated learner who has studied one word at the given times."""
    model, params = load_model("clarion")
    model.reset([WORD], {**params, "rule": rule}, seed)
    for t in study_times:
        model.study(WORD, t)
    return model


def test_unseen_word_is_not_recalled():
    r = learner([]).test(WORD, HOUR)
    assert r.p_recall == 0 and not r.recalled


def test_memory_fades():
    m = learner([0])
    assert m.test(WORD, HOUR).p_recall > m.test(WORD, 7 * DAY).p_recall


def test_test_does_not_teach():
    m = learner([0])
    before = m.test(WORD, DAY).p_recall
    assert m.test(WORD, DAY).p_recall == before


def test_explicit_chunk_grows_with_repetition():
    def mean_uses(n):
        times = [i * 1200 for i in range(n)]
        return sum(len(learner(times, seed=s).chunk.get("w01", [])) for s in range(50)) / 50

    assert mean_uses(1) == 0  # nothing to recall the first time
    assert mean_uses(2) < mean_uses(4) < mean_uses(8)


def test_once_per_session_ignores_the_second_repetition():
    one, two = learner([0], "R2"), learner([0, 1200], "R2")
    assert two.test(WORD, DAY).p_recall == pytest.approx(one.test(WORD, DAY).p_recall, rel=0.01)