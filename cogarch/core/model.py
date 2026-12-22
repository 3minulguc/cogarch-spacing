"""Base class every architecture implements."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from .types import Item, Response, TraceEvent


class MemoryModel(ABC):
    """A simulated learner.

    The runner calls, for each simulated learner (seed):
        reset(items, params, seed)
        then, in time order, study(item, t) or test(item, t) for each schedule event.
    Time t is in seconds since day 0, 09:00 and never decreases.
    """

    name: str = "base"

    @abstractmethod
    def reset(self, items: list[Item], params: dict[str, Any], seed: int) -> None:
        """Start a new learner with empty memory. Use seed for all randomness."""

    @abstractmethod
    def study(self, item: Item, t: float) -> list[TraceEvent]:
        """The card is shown with both sides. Return the CoALA trace of this step."""

    @abstractmethod
    def test(self, item: Item, t: float) -> Response:
        """Only the English cue is shown; try to produce the Turkish answer.

        Response.p_recall is required: the probability (0..1) that this item is recalled
        at time t. The runner rejects anything outside that range.
        """
