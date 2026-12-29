"""Runtime paths. Values are read when needed so tests can change them."""

from __future__ import annotations

import os
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CHART_DIR = BACKEND_ROOT / "data" / "charts"
DEFAULT_KNOWLEDGE_DIR = BACKEND_ROOT / "data" / "knowledge"
DEFAULT_TESSDATA_DIR = BACKEND_ROOT / "data" / "tessdata"


def chart_store_dir() -> Path:
    configured = os.environ.get("CHART_STORE_DIR")
    if configured:
        return Path(configured)
    return DEFAULT_CHART_DIR


def knowledge_store_dir() -> Path:
    configured = os.environ.get("KNOWLEDGE_DIR")
    if configured:
        return Path(configured)
    return DEFAULT_KNOWLEDGE_DIR


def tessdata_dir() -> Path:
    configured = os.environ.get("TESSDATA_DIR")
    if configured:
        return Path(configured)
    return DEFAULT_TESSDATA_DIR
