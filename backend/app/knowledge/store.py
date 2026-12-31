"""On-disk passage store. Loaded once per process and cleared after ingest."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.core.config import knowledge_store_dir
from app.knowledge.chunk import Passage
from app.knowledge.normalize import find_dignities, find_houses, find_nakshatras, find_planets, find_signs, fold
from app.knowledge.placements import placement_keys


@dataclass(frozen=True)
class KnowledgeIndex:
    passages: tuple[Passage, ...]
    books: tuple[str, ...]
    built_at: str | None
    by_placement: dict[str, tuple[Passage, ...]]
    folded_by_id: dict[str, str]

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
    from app.knowledge.bundle import ensure_knowledge_files

    ensure_knowledge_files()
    return _load_index(str(index_path()), str(manifest_path()))


def clear_index_cache() -> None:
    _load_index.cache_clear()
    from app.knowledge.retrieve import clear_search_cache

    clear_search_cache()


KEYS_VERSION = 3


def save_index(passages: list[Passage], manifest: dict) -> None:
    directory = knowledge_dir()
    directory.mkdir(parents=True, exist_ok=True)
    payload = dict(manifest)
    payload["keys_version"] = KEYS_VERSION
    lines = [json.dumps(passage.to_json(), ensure_ascii=False) for passage in passages]
    index_path().write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    manifest_path().write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    clear_index_cache()


@lru_cache(maxsize=4)
def _load_index(passages_file: str, manifest_file: str) -> KnowledgeIndex:
    path = Path(passages_file)
    if not path.is_file():
        return KnowledgeIndex(passages=(), books=(), built_at=None, by_placement={}, folded_by_id={})
    passages: list[Passage] = []
    manifest = Path(manifest_file)
    payload = json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else {}
    refresh = payload.get("keys_version") != KEYS_VERSION
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            passage = Passage.from_json(json.loads(line))
            if refresh:
                passage.planets = find_planets(passage.text)
                passage.signs = find_signs(passage.text)
                passage.houses = find_houses(passage.text)
                passage.nakshatras = find_nakshatras(passage.text)
                passage.dignities = find_dignities(passage.text)
                passage.placements = placement_keys(passage.text)
            passages.append(passage)
    books: list[str] = []
    built_at = None
    if payload:
        books = [item["title"] for item in payload.get("books", []) if item.get("passages")]
        built_at = payload.get("built_at")
    if refresh and passages:
        save_index(passages, payload or {"books": [], "built_at": built_at})
    by_placement: dict[str, list[Passage]] = {}
    for passage in passages:
        for key in passage.placements:
            by_placement.setdefault(key, []).append(passage)
    return KnowledgeIndex(
        passages=tuple(passages),
        books=tuple(books),
        built_at=built_at,
        by_placement={key: tuple(value) for key, value in by_placement.items()},
        folded_by_id={passage.id: fold(passage.text) for passage in passages},
    )
