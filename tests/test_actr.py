import json
import math

import pytest

from cogarch.core import DAY, HOUR, Item
from cogarch.models.actr import create_model
from cogarch.sim.runner import load_model, run_one
from cogarch.sim.schedules import build_schedule, load_items

ITEM = Item("w20", "generation", "nesil", 0.5)


@pytest.fixture
def params():
    return {**load_model("actr")[1], "rule": "R1"}


def without_learner_noise(params):
    return {**params, "learner_threshold_sd": 0.0, "learner_decay_sd": 0.0}


def p_after(params, lag):
    model = create_model()
    model.reset([ITEM], without_learner_noise(params), seed=0)
    model.study(ITEM, 0.0)
    model._advance(lag)
    return model.recall_probability(ITEM)


def retention_probability(params, schedule, label="retention_7d"):
    """Mean recall probability at one test, from study alone (other tests skipped)."""
    items = load_items()
    by_id = {it.item_id: it for it in items}
    model = create_model()
    model.reset(items, without_learner_noise(params), seed=0)
    probabilities = []
    for ev in build_schedule(schedule, items):
        if ev.type == "study":
            model.study(by_id[ev.item_id], ev.t)
        elif ev.label == label:
            probabilities.append(model.test(by_id[ev.item_id], ev.t).p_recall)
    return sum(probabilities) / len(items)


def test_one_hour_beats_one_week(params):
    assert p_after(params, HOUR) > p_after(params, 7 * DAY)


@pytest.mark.parametrize("label", ["retention_7d", "retention_14d", "retention_21d", "retention_28d"])
def test_spaced_beats_massed_at_every_delay(params, label):
    assert (retention_probability(params, "spaced", label)
            > retention_probability(params, "massed", label))


def test_no_spacing_benefit_with_fixed_decay(params):
    """The benefit comes from activation-dependent decay: with c = 0 it disappears."""
    fixed = {**params, "decay_scale": 0.0}
    assert retention_probability(fixed, "spaced") <= retention_probability(fixed, "massed")


def test_activation_matches_hand_calculation(params):
    model = create_model()
    model.reset([ITEM], without_learner_noise(params), seed=0)
    a, c = params["decay_intercept"], params["decay_scale"]
    model.study(ITEM, 0.0)
    model.study(ITEM, 100.0)
    model._advance(300.0)
    second_decay = c * 100.0 ** -a + a
    assert model.activation("w20") == pytest.approx(math.log(300.0 ** -a + 200.0 ** -second_decay))


def test_unseen_item_is_not_recalled(params):
    model = create_model()
    model.reset([ITEM], params, seed=0)
    resp = model.test(ITEM, 0.0)
    assert not resp.recalled and resp.answer is None and resp.p_recall == 0.0
    assert math.isfinite(resp.latency_s)


@pytest.mark.parametrize("enabled, expected", [(True, 2), (False, 1)])
def test_testing_effect_switch(params, enabled, expected):
    model = create_model()
    easy = {**without_learner_noise(params), "threshold": -50.0, "test_is_practice": enabled}
    model.reset([ITEM], easy, seed=0)
    model.study(ITEM, 0.0)
    assert model.test(ITEM, 60.0).recalled
    assert len(model.traces["w20"]) == expected


def test_tests_do_not_change_memory_by_default(params):
    model = create_model()
    model.reset([ITEM], {**params, "threshold": -50.0}, seed=0)
    model.study(ITEM, 0.0)
    before = list(model.traces["w20"])
    assert model.test(ITEM, 60.0).recalled
    assert model.traces["w20"] == before


def test_weight_scales_the_new_trace(params):
    """Under R3 the second trace enters activation multiplied by 1 - p_recall."""
    model = create_model()
    model.reset([ITEM], {**without_learner_noise(params), "rule": "R3"}, seed=0)
    model.study(ITEM, 0.0)
    model._advance(100.0)
    p = model.recall_probability(ITEM)
    model.study(ITEM, 100.0)
    model._advance(300.0)
    (_, d1, w1), (_, d2, w2) = model.traces["w20"]
    assert (w1, w2) == (1.0, pytest.approx(1 - p))
    assert model.activation("w20") == pytest.approx(math.log(300.0 ** -d1 + w2 * 200.0 ** -d2))


@pytest.mark.parametrize("schedule, expected", [("massed", 1), ("spaced", 4)])
def test_once_per_session_keeps_one_trace_per_session(params, schedule, expected):
    items = load_items()
    by_id = {it.item_id: it for it in items}
    model = create_model()
    model.reset(items, {**params, "rule": "R2"}, seed=0)
    for ev in build_schedule(schedule, items):
        if ev.type == "study":
            model.study(by_id[ev.item_id], ev.t)
    assert {len(tr) for tr in model.traces.values()} == {expected}


def test_runner_is_reproducible_and_trace_is_valid_json(tmp_path):
    model, params = load_model("actr")
    first = run_one(model, params, "spaced", 3, tmp_path / "a", trace=True)
    second = run_one(model, params, "spaced", 3, tmp_path / "b")
    assert first.read_text() == second.read_text()
    lines = (tmp_path / "a" / "spaced_seed3_trace.jsonl").read_text(encoding="utf-8").splitlines()
    events = [json.loads(line, parse_constant=pytest.fail) for line in lines]
    assert {e["phase"] for e in events} == {"observe", "retrieve", "learn", "act"}
