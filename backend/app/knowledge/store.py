"""On-disk passage store. Loaded once per process and cleared after ingest."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.core.config import knowledge_store_dir
from app.knowledge.chunk import Passage


@dataclass(frozen=True)
class KnowledgeIndex:
    passages: tuple[Passage, ...]
    books: tuple[str, ...]
    built_at: str | None
    by_placement: dict[str, tuple[Passage, ...]]

    @property
    def ready(self) -> bool:
        return bool(self.passages)


def knowledge_dir() -> Path:
    return knowledge_store_dir()


def index_path() -> Path:
    return knowledge_dir() / "passages.jsonl"


def manifest_path() -> Path:
    return knowledge_dir() / "manifest.json"


def load_index() -> KnowledgeIndex:
    return _load_index(str(index_path()), str(manifest_path()))


def clear_index_cache() -> None:
    _load_index.cache_clear()


def save_index(passages: list[Passage], manifest: dict) -> None:
    directory = knowledge_dir()
    directory.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(passage.to_json(), ensure_ascii=False) for passage in passages]
    index_path().write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    manifest_path().write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    clear_index_cache()


@lru_cache(maxsize=4)
def _load_index(passages_file: str, manifest_file: str) -> KnowledgeIndex:
    path = Path(passages_file)
    if not path.is_file():
        return KnowledgeIndex(passages=(), books=(), built_at=None, by_placement={})
    passages: list[Passage] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            passages.append(Passage.from_json(json.loads(line)))
    books: list[str] = []
    built_at = None
    manifest = Path(manifest_file)
    if manifest.is_file():
        payload = json.loads(manifest.read_text(encoding="utf-8"))
        books = [item["title"] for item in payload.get("books", []) if item.get("passages")]
        built_at = payload.get("built_at")
    by_placement: dict[str, list[Passage]] = {}
    for passage in passages:
        for key in passage.placements:
            by_placement.setdefault(key, []).append(passage)
    return KnowledgeIndex(
        passages=tuple(passages),
        books=tuple(books),
        built_at=built_at,
        by_placement={key: tuple(value) for key, value in by_placement.items()},
    )
