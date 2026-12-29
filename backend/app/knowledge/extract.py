"""Extract page text from a local PDF, using OCR when a page has no readable text."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from app.core.config import tessdata_dir
from app.knowledge.normalize import clean_text, latin_ratio, text_is_readable

OCR_SCRIPT = Path(__file__).with_name("ocr_windows.ps1")
MIN_TEXT_CHARS = 40
TESSERACT_CANDIDATES = (
    Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
    Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
)


def extract_pdf_pages(pdf_path: Path, work_dir: Path) -> list[tuple[int, str, str]]:
    """Return (page_number, text, method) for every page."""
    import pymupdf

    document = pymupdf.open(pdf_path)
    pages: list[tuple[int, str, str]] = []
    ocr_needed: list[int] = []
    try:
        for index, page in enumerate(document):
            text = clean_text(page.get_text("text") or "")
            if _keep_text_layer(text):
                pages.append((index + 1, text, "text"))
            else:
                pages.append((index + 1, "", "empty"))
                ocr_needed.append(index)
        if ocr_needed:
            ocr_text = _ocr_pages(document, ocr_needed, work_dir / pdf_path.stem)
            for index in ocr_needed:
                text = clean_text(ocr_text.get(index, ""))
                readable = text_is_readable(text) or (len(text) >= MIN_TEXT_CHARS and latin_ratio(text) >= 0.55)
                method = "ocr" if readable else "empty"
                pages[index] = (index + 1, text if method == "ocr" else "", method)
    finally:
        document.close()
    return pages


def _keep_text_layer(text: str) -> bool:
    """Keep a text layer only when it is readable English.

    Custom-font Hindi and scan pages are rendered and read with OCR.
    """
    return len(text) >= MIN_TEXT_CHARS and latin_ratio(text) >= 0.55


def _ocr_pages(document: object, page_indexes: list[int], work_dir: Path) -> dict[int, str]:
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
    tesseract = _tesseract_path()
    if tesseract is not None:
        _ocr_with_tesseract(tesseract, image_dir, text_dir, page_indexes)
    elif sys.platform == "win32":
        _ocr_with_windows(image_dir, text_dir)
    extracted: dict[int, str] = {}
    for index in page_indexes:
        text_path = text_dir / f"{index + 1:04d}.txt"
        if text_path.is_file():
            extracted[index] = text_path.read_text(encoding="utf-8", errors="replace")
    return extracted


def _tesseract_path() -> Path | None:
    configured = os.environ.get("TESSERACT_PATH")
    if configured and Path(configured).is_file():
        return Path(configured)
    for candidate in TESSERACT_CANDIDATES:
        if candidate.is_file():
            return candidate
    return None


def _ocr_with_tesseract(tesseract: Path, image_dir: Path, text_dir: Path, page_indexes: list[int]) -> None:
    tessdata = tessdata_dir()
    languages = "hin+eng" if (tessdata / "hin.traineddata").is_file() else "eng"
    env = os.environ.copy()
    if tessdata.is_dir():
        env["TESSDATA_PREFIX"] = str(tessdata)
    total = len(page_indexes)
    for offset, index in enumerate(page_indexes, start=1):
        image_path = image_dir / f"{index + 1:04d}.png"
        text_path = text_dir / f"{index + 1:04d}.txt"
        if text_path.is_file() or not image_path.is_file():
            continue
        print(f"  ocr {offset}/{total} {image_path.name}", flush=True)
        completed = subprocess.run(
            [
                str(tesseract),
                str(image_path),
                str(text_path.with_suffix("")),
                "-l",
                languages,
                "--psm",
                "6",
            ],
            check=False,
            capture_output=True,
            text=True,
            env=env,
        )
        if completed.returncode != 0 and not text_path.is_file():
            text_path.write_text("", encoding="utf-8")


def _ocr_with_windows(image_dir: Path, text_dir: Path) -> None:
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
