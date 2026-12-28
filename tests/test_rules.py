import pytest

from cogarch.core import DAY, LearningRule


def weights(rule, events, p):
    r = LearningRule(rule, seed=0)
    return [r.study("w01", t, p).weight for t in events]


TWO_SESSIONS = [0, 1200, 2 * DAY, 2 * DAY + 1200]  # two repetitions on two days


@pytest.mark.parametrize("rule, p, expected", [
    ("R1", 0.8, [1, 1, 1, 1]),
    ("R2", 0.8, [1, 0, 1, 0]),
    ("R3", 0.8, [1, 0.2, 0.2, 0.2]),
    ("R4", 1.0, [1, 1, 1, 1]),
    ("R4", 0.0, [1, 0, 0, 0]),
])
def test_weights(rule, p, expected):
    assert weights(rule, TWO_SESSIONS, p) == pytest.approx(expected)


def test_session_depends_on_the_gap_between_cards_not_between_repetitions():
    """The same word can return after more than 30 minutes inside one session."""
    r = LearningRule("R2", seed=0)
    r.study("w01", 0, 0.5)
    for k in range(1, 79):
        r.study(f"x{k}", 30 * k, 0.5)
    assert r.study("w01", 30 * 79, 0.5).weight == 0


def test_unknown_rule():
    with pytest.raises(ValueError, match="unknown rule"):
        LearningRule("R9", seed=0)
