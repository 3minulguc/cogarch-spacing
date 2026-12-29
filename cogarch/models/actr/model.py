"""ACT-R declarative memory with activation-dependent decay (Pavlik & Anderson).

Each EN-TR pair is one chunk. Every presentation j leaves a trace that decays as a
power function of its age, and the chunk's activation sums the traces:

    m = ln( sum_j w_j * age_j ** -d_j )    d_j = c * exp(m at presentation j) + a

w_j is the weight the shared learning rule gives to the repetition (always 1 under R1).
A card repeated while still active gets a large d_j and is forgotten faster; under R1
this is the only source of the spacing effect. Plain Python, not the ACT-R software.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np

from cogarch.core import Item, LearningRule, MemoryModel, Response, TraceEvent
from cogarch.core.rules import SESSION_GAP


def _rounded(x: float) -> float | None:
    """Trace-friendly number; None for the activation of a never-seen chunk."""
    return round(x, 4) if math.isfinite(x) else None


class ActrModel(MemoryModel):
    name = "actr"

    def reset(self, items: list[Item], params: dict[str, Any], seed: int) -> None:
        self.p = params
        self.rng = np.random.default_rng(seed)
        self.rule = LearningRule(params["rule"], seed)
        decay_factor = math.exp(self.rng.normal(0.0, params["learner_decay_sd"]))
        self.a = params["decay_intercept"] * decay_factor
        self.c = params["decay_scale"] * decay_factor
        self.tau = params["threshold"] + self.rng.normal(0.0, params["learner_threshold_sd"])
        self.mean_difficulty = sum(it.difficulty for it in items) / len(items)
        # item_id -> [(time on the memory clock, decay rate, weight), ...]
        self.traces: dict[str, list[tuple[float, float, float]]] = {}
        self.clock = 0.0
        self.last_t: float | None = None
        self.cycle = 0

    # --- memory equations ---

    def _advance(self, t: float) -> None:
        """Move the memory clock to t; time between sessions is scaled by h."""
        if self.last_t is not None:
            gap = t - self.last_t
            if gap > SESSION_GAP:
                gap *= self.p["between_session_scale"]
            self.clock += gap
        self.last_t = t

    def activation(self, item_id: str) -> float:
        """Activation at the current memory clock, without noise."""
        traces = self.traces.get(item_id)
        if not traces:
            return -math.inf
        floor = self.p["min_lag_s"]
        return math.log(sum(w * max(self.clock - t0, floor) ** -d for t0, d, w in traces))

    def item_threshold(self, item: Item) -> float:
        return self.tau + self.p["difficulty_weight"] * (item.difficulty - self.mean_difficulty)

    def recall_probability(self, item: Item) -> float:
        """Probability that activation plus logistic noise exceeds the threshold."""
        m = self.activation(item.item_id)
        if m == -math.inf:
            return 0.0
        return 1.0 / (1.0 + math.exp((self.item_threshold(item) - m) / self.p["noise_s"]))

    def _learn(self, item: Item, t: float, source: str, weight: float) -> TraceEvent:
        """Add a trace of the given weight; weight 0 leaves memory unchanged."""
        before = self.activation(item.item_id)
        decay = self.c * math.exp(before) + self.a
        traces = self.traces.setdefault(item.item_id, [])
        if weight > 0:
            traces.append((self.clock, decay, weight))
        return TraceEvent(t, self.cycle, "learn", "semantic", item.item_id, {
            "source": source,
            "weight": _rounded(weight),
            "activation_before": _rounded(before),
            "decay": _rounded(decay) if weight > 0 else None,
            "n_traces": len(traces),
        })

    # --- MemoryModel interface ---

    def study(self, item: Item, t: float) -> list[TraceEvent]:
        self._advance(t)
        self.cycle += 1
        outcome = self.rule.study(item.item_id, t, self.recall_probability(item))
        return [
            TraceEvent(t, self.cycle, "observe", "working", item.item_id,
                       {"goal": "study", "imaginal": {"cue": item.en, "answer": item.tr}}),
            self._learn(item, t, "study", outcome.weight),
        ]

    def test(self, item: Item, t: float) -> Response:
        self._advance(t)
        self.cycle += 1
        m = self.activation(item.item_id)
        threshold = self.item_threshold(item)
        probability = self.recall_probability(item)
        # Same as drawing `recalled` with p_recall, but the noisy value also sets latency.
        noisy = m + self.rng.logistic(0.0, self.p["noise_s"])
        recalled = noisy > threshold
        # A failed retrieval ends when a chunk exactly at threshold would have arrived.
        latency = (self.p["fixed_time_s"]
                   + self.p["latency_factor_s"] * math.exp(-(noisy if recalled else threshold)))
        answer = item.tr if recalled else None

        trace = [
            TraceEvent(t, self.cycle, "observe", "working", item.item_id,
                       {"goal": "test", "imaginal": {"cue": item.en}}),
            TraceEvent(t, self.cycle, "retrieve", "semantic", item.item_id, {
                "activation": _rounded(m),
                "noisy_activation": _rounded(noisy),
                "threshold": _rounded(threshold),
                "p_recall": _rounded(probability),
                "recalled": recalled,
            }),
            TraceEvent(t, self.cycle, "act", "none", item.item_id,
                       {"answer": answer, "latency_s": _rounded(latency)}),
        ]
        if recalled and self.p["test_is_practice"]:
            trace.append(self._learn(item, t, "retrieval", 1.0))
        return Response(item.item_id, recalled, answer, latency, probability, trace)
