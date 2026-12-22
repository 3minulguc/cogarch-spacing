import json
import math

import pytest

from cogarch.core import DAY, HOUR, Item
from cogarch.models.actr import create_model
from cogarch.sim.runner import load_model, run_one
from cogarch.sim.schedules import build_schedule, load_items

ITEM = Item("w01", "reluctant", "isteksiz", 0.5)


@pytest.fixture
def params():
    return load_model("actr")[1]


def without_learner_noise(params):
    return {**params, "learner_threshold_sd": 0.0, "learner_decay_sd": 0.0}


def p_after(params, lag):
    model = create_model()
    model.reset([ITEM], without_learner_noise(params), seed=0)
    model.study(ITEM, 0.0)
    model._advance(lag)
    return model.recall_probability(ITEM)


def day14_probability(params, schedule):
    """Mean day-14 recall probability from study alone (tests skipped)."""
    items = load_items()
    by_id = {it.item_id: it for it in items}
    model = create_model()
    model.reset(items, without_learner_noise(params), seed=0)
    for ev in build_schedule(schedule, items):
        if ev.type == "study":
            model.study(by_id[ev.item_id], ev.t)
    model._advance(14 * DAY)
    return sum(model.recall_probability(it) for it in items) / len(items)


def test_one_hour_beats_one_week(params):
    assert p_after(params, HOUR) > p_after(params, 7 * DAY)


def test_spaced_beats_massed_on_day14(params):
    assert day14_probability(params, "spaced") > day14_probability(params, "massed")


def test_no_spacing_benefit_with_fixed_decay(params):
    """The benefit comes from activation-dependent decay: with c = 0 it disappears."""
    fixed = {**params, "decay_scale": 0.0}
    assert day14_probability(fixed, "spaced") <= day14_probability(fixed, "massed")


def test_activation_matches_hand_calculation(params):
    model = create_model()
    model.reset([ITEM], without_learner_noise(params), seed=0)
    a, c = params["decay_intercept"], params["decay_scale"]
    model.study(ITEM, 0.0)
    model.study(ITEM, 100.0)
    model._advance(300.0)
    second_decay = c * 100.0 ** -a + a
    assert model.activation("w01") == pytest.approx(math.log(300.0 ** -a + 200.0 ** -second_decay))


def test_unseen_item_is_not_recalled(params):
    model = create_model()
    model.reset([ITEM], params, seed=0)
    resp = model.test(ITEM, 0.0)
    assert not resp.recalled and resp.answer is None and math.isfinite(resp.latency_s)


@pytest.mark.parametrize("enabled, expected", [(True, 2), (False, 1)])
def test_testing_effect_switch(params, enabled, expected):
    model = create_model()
    easy = {**without_learner_noise(params), "threshold": -50.0, "test_is_practice": enabled}
    model.reset([ITEM], easy, seed=0)
    model.study(ITEM, 0.0)
    assert model.test(ITEM, 60.0).recalled
    assert len(model.traces["w01"]) == expected


def test_runner_is_reproducible_and_trace_is_valid_json(tmp_path):
    model, params = load_model("actr")
    first = run_one(model, params, "spaced", 3, tmp_path / "a", trace=True)
    second = run_one(model, params, "spaced", 3, tmp_path / "b")
    assert first.read_text() == second.read_text()
    lines = (tmp_path / "a" / "spaced_seed3_trace.jsonl").read_text(encoding="utf-8").splitlines()
    events = [json.loads(line, parse_constant=pytest.fail) for line in lines]
    assert {e["phase"] for e in events} == {"observe", "retrieve", "learn", "act"}
