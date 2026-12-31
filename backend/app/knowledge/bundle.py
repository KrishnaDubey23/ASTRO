"""Download the ingested book index when the live service has no local copy."""

from __future__ import annotations

import os
import tarfile
import tempfile
import threading
from pathlib import Path
from urllib.parse import urlparse

import httpx

from app.knowledge.store import clear_index_cache, index_path, knowledge_dir, manifest_path

DEFAULT_BUNDLE_URL = (
    "https://github.com/KrishnaDubey23/ASTRO/releases/download/"
    "knowledge-index-v1/knowledge-index.tar.gz"
)
_ALLOWED_HOSTS = {
    "github.com",
    "objects.githubusercontent.com",
    "release-assets.githubusercontent.com",
}
_INDEX_FILES = {"manifest.json", "passages.jsonl"}
_LOCK = threading.Lock()


def bundle_url() -> str | None:
    configured = os.environ.get("KNOWLEDGE_BUNDLE_URL")
    if configured is not None:
        cleaned = configured.strip()
        return cleaned or None
    if os.environ.get("KNOWLEDGE_DIR"):
        return None
    return DEFAULT_BUNDLE_URL


def ensure_knowledge_files() -> None:
    if index_path().is_file() and manifest_path().is_file():
        return
    url = bundle_url()
    if not url:
        return
    with _LOCK:
        if index_path().is_file() and manifest_path().is_file():
            return
        try:
            _install_bundle(url)
        except Exception as exc:
            print(f"knowledge bundle was not installed: {exc}")


def _install_bundle(url: str) -> None:
    _assert_allowed_url(url)
    directory = knowledge_dir()
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / "knowledge-index.tar.gz"
        _download_bundle(url, archive)
        _extract_index(archive, directory)
    if not index_path().is_file() or not manifest_path().is_file():
        raise RuntimeError("The knowledge bundle did not contain the index files.")
    clear_index_cache()


def _download_bundle(url: str, destination: Path) -> None:
    with httpx.Client(follow_redirects=True, timeout=60.0) as client:
        response = client.get(url)
        response.raise_for_status()
        destination.write_bytes(response.content)


def _extract_index(archive: Path, destination: Path) -> None:
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar.getmembers():
            name = Path(member.name).name
            if name not in _INDEX_FILES or not member.isfile():
                continue
            source = tar.extractfile(member)
            if source is None:
                continue
            (destination / name).write_bytes(source.read())


def _assert_allowed_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in _ALLOWED_HOSTS:
        raise RuntimeError("The knowledge bundle URL is not an allowed HTTPS GitHub release.")
