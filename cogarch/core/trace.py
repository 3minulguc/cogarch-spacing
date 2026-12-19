"""Writes CoALA trace events as JSON lines."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from .types import TraceEvent


class TraceWriter:
    def __init__(self, path: str | Path | None):
        self.path = Path(path) if path else None
        self._fh = None
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._fh = self.path.open("w", encoding="utf-8")

    def write(self, events: Iterable[TraceEvent], **extra) -> None:
        if not self._fh:
            return
        for ev in events:
            self._fh.write(json.dumps({**extra, **ev.to_dict()}, ensure_ascii=False) + "\n")

    def close(self) -> None:
        if self._fh:
            self._fh.close()
            self._fh = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
