from pathlib import Path

import pymupdf

from config import (
    MAX_PDF_SIZE_MB,
    MAX_PDF_PAGES,
    MIN_TEXT_CHARACTERS,
    OCR_DPI
)


def validate_pdf(file_path):

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Document not found: {path}"
        )

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    size_mb = path.stat().st_size / (1024 * 1024)

    if size_mb > MAX_PDF_SIZE_MB:
        raise ValueError("PDF exceeds maximum file size.")

    return path


def open_pdf(file_path):

    path = validate_pdf(file_path)

    document = pymupdf.open(path)

    if not document.is_pdf:
        document.close()
        raise ValueError("Invalid PDF document.")

    if document.needs_pass:
        document.close()
        raise ValueError("Password-protected PDF.")

    if len(document) > MAX_PDF_PAGES:
        document.close()
        raise ValueError("PDF exceeds maximum page count.")

    return document


def extract_page_text(page):

    return page.get_text("text", sort=True).strip()


def has_usable_text(text):

    meaningful_characters = sum(
        character.isalnum()
        for character in text
    )

    return meaningful_characters >= MIN_TEXT_CHARACTERS


def render_page(page):

    pixmap = page.get_pixmap(
        dpi=OCR_DPI,
        colorspace=pymupdf.csRGB,
        alpha=False
    )

    return pixmap.tobytes("png")