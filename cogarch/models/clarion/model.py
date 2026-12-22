"""CLARION model (NACS): implicit bottom level + explicit top level."""
from __future__ import annotations

import math
import random
from typing import Any

from cogarch.core import HOUR, Item, MemoryModel, Response, TraceEvent


class ClarionModel(MemoryModel):
    name = "clarion"

    # A new learner with empty memory
    def reset(self, items: list[Item], params: dict[str, Any], seed: int) -> None:
        self.p = params
        self.rng = random.Random(seed)
        noise = math.exp(self.rng.gauss(0, params["learner_noise_sd"]))
        self.a_fast = params["a_fast"] * noise
        self.a_slow = params["a_slow"] * noise
        self.fast: dict[str, float] = {}
        self.slow: dict[str, float] = {}
        self.last: dict[str, float] = {}
        self.chunk: dict[str, list[float]] = {}
        self.cycle = 0

    # Fast and slow trace after forgetting
    def _traces(self, item: Item, t: float) -> tuple[float, float]:
        k = item.item_id
        if k not in self.last:
            return 0.0, 0.0
        hours = (t - self.last[k]) / HOUR
        return (self.fast[k] * math.exp(-hours / self.p["tau_fast_h"]),
                self.slow[k] * math.exp(-hours / self.p["tau_slow_h"]))

    # Bottom level: implicit strength
    def _bottom(self, item: Item, t: float) -> float:
        fast, slow = self._traces(item, t)
        return min(1.0, fast + slow) * (1 - self.p["difficulty_weight"] * item.difficulty)

    # Top level: how accessible the explicit chunk is
    def _top(self, item: Item, t: float) -> float:
        times = self.chunk.get(item.item_id)
        if not times:
            return 0.0
        b = math.log(sum(((t - u) / HOUR) ** -self.p["decay_d"] for u in times))
        return 1 / (1 + math.exp(-(b - self.p["theta"]) / self.p["s"]))

    # Integration of the two levels
    def _recall(self, item: Item, t: float) -> tuple[float, float, float]:
        bottom, top = self._bottom(item, t), self._top(item, t)
        return self.p["beta"] * top + (1 - self.p["beta"]) * bottom, top, bottom

    # Create or strengthen the explicit chunk, at most once per session
    def _strengthen(self, item: Item, t: float) -> bool:
        times = self.chunk.setdefault(item.item_id, [])
        if self.p["once_per_session"] and times and t - times[-1] < self.p["session_gap_h"] * HOUR:
            return False
        times.append(t)
        return True

    # The card is shown: try to recall, then learn
    def study(self, item: Item, t: float) -> list[TraceEvent]:
        self.cycle += 1
        p, _, _ = self._recall(item, t)
        ok = self.rng.random() < p
        up = self._strengthen(item, t) if ok else False
        fast, slow = self._traces(item, t)
        missing = 1 - min(1.0, fast + slow)
        k = item.item_id
        self.fast[k], self.slow[k] = fast + self.a_fast * missing, slow + self.a_slow * missing
        self.last[k] = t
        return [
            TraceEvent(t, self.cycle, "observe", "working", k, {"cue": item.en, "answer": item.tr}),
            TraceEvent(t, self.cycle, "retrieve", "semantic", k, {"p_recall": round(p, 4), "success": ok}),
            TraceEvent(t, self.cycle, "learn", "procedural", k,
                       {"fast": round(self.fast[k], 4), "slow": round(self.slow[k], 4)}),
            TraceEvent(t, self.cycle, "learn", "semantic", k, {"chunk_strengthened": up}),
        ]

    # Only the English word is shown: answer or give up
    def test(self, item: Item, t: float) -> Response:
        self.cycle += 1
        p, top, bottom = self._recall(item, t)
        ok = self.rng.random() < p
        answer = item.tr if ok else None
        if ok:
            latency = self.p["latency_base_s"] + self.p["latency_scale_s"] * (1 - p)
        else:
            latency = self.p["fail_latency_s"]
        k = item.item_id
        trace = [
            TraceEvent(t, self.cycle, "observe", "working", k, {"cue": item.en}),
            TraceEvent(t, self.cycle, "retrieve", "procedural", k, {"bottom": round(bottom, 4)}),
            TraceEvent(t, self.cycle, "retrieve", "semantic", k, {"top": round(top, 4)}),
            TraceEvent(t, self.cycle, "reason", "working", k, {"p_recall": round(p, 4)}),
            TraceEvent(t, self.cycle, "act", "none", k, {"answer": answer}),
        ]
        return Response(item_id=k, recalled=ok, answer=answer, latency_s=latency,
                        p_recall=p, trace=trace)