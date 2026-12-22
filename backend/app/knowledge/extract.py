"""Extract page text from a local PDF, using OCR when a page has no text layer."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from app.knowledge.normalize import clean_text

OCR_SCRIPT = Path(__file__).with_name("ocr_windows.ps1")
MIN_TEXT_CHARS = 40


def extract_pdf_pages(pdf_path: Path, work_dir: Path) -> list[tuple[int, str, str]]:
    """Return (page_number, text, method) for every page."""
    import pymupdf

    document = pymupdf.open(pdf_path)
    pages: list[tuple[int, str, str]] = []
    ocr_needed: list[int] = []
    try:
        for index, page in enumerate(document):
            text = clean_text(page.get_text("text") or "")
            if len(text) >= MIN_TEXT_CHARS:
                pages.append((index + 1, text, "text"))
            else:
                pages.append((index + 1, "", "empty"))
                ocr_needed.append(index)
        if ocr_needed:
            ocr_text = _ocr_pages(document, ocr_needed, work_dir / pdf_path.stem)
            for index in ocr_needed:
                text = clean_text(ocr_text.get(index, ""))
                method = "ocr" if len(text) >= MIN_TEXT_CHARS else "empty"
                pages[index] = (index + 1, text, method)
    finally:
        document.close()
    return pages


def _ocr_pages(document: object, page_indexes: list[int], work_dir: Path) -> dict[int, str]:
    if sys.platform != "win32":
        return {}
    image_dir = work_dir / "images"
    text_dir = work_dir / "ocr"
    image_dir.mkdir(parents=True, exist_ok=True)
    text_dir.mkdir(parents=True, exist_ok=True)
    import pymupdf

    for index in page_indexes:
        image_path = image_dir / f"{index + 1:04d}.png"
        if image_path.is_file():
            continue
        page = document[index]
        pixmap = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
        pixmap.save(image_path)
    completed = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-File",
            str(OCR_SCRIPT),
            str(image_dir),
            str(text_dir),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or "Windows OCR failed.")
    extracted: dict[int, str] = {}
    for index in page_indexes:
        text_path = text_dir / f"{index + 1:04d}.txt"
        if text_path.is_file():
            extracted[index] = text_path.read_text(encoding="utf-8", errors="replace")
    return extracted
