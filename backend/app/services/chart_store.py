"""JSON chart store.

PostgreSQL is not required for this MVP. Charts survive a process restart
and are lost if this directory is deleted. Chart ids are UUIDs, so a request
cannot choose a path outside the store.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path

from app.core.config import chart_store_dir


class ChartStore:
    def __init__(self, directory: Path | None = None) -> None:
        self.directory = directory or chart_store_dir()

    def save(self, chart_id: str, payload: dict) -> None:
        target = self._path(chart_id)
        self.directory.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix(".tmp")
        temporary.write_text(json.dumps(payload, allow_nan=False), encoding="utf-8")
        temporary.replace(target)

    def get(self, chart_id: str) -> dict | None:
        target = self._path(chart_id)
        if not target.is_file():
            return None
        return json.loads(target.read_text(encoding="utf-8"))

    def _path(self, chart_id: str) -> Path:
        try:
            parsed = uuid.UUID(chart_id)
        except ValueError as exc:
            raise ValueError("Chart id is not a UUID.") from exc
        return self.directory / f"{parsed}.json"
