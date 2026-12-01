import hashlib
from pathlib import Path
from time import perf_counter

from services.pdf_service import (
    open_pdf,
    extract_page_text,
    has_usable_text,
    render_page
)

from services.ocr_service import extract_text_with_ocr

from services.text_processor import normalize_text


def calculate_file_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for chunk in iter(
            lambda: file.read(8192), b""
        ):
            sha256.update(chunk)

    return sha256.hexdigest()


def process_document(file_path):

    start_time = perf_counter()

    path = Path(file_path)

    pages = []
    warnings = []

    with open_pdf(path) as document:

        for page_number, page in enumerate(
            document,
            start=1
        ):

            raw_text = extract_page_text(page)

            extraction_method = "DIRECT"

            if not has_usable_text(raw_text):

                image_bytes = render_page(page)

                raw_text = extract_text_with_ocr(
                    image_bytes
                )

                extraction_method = "OCR"

            cleaned_text = normalize_text(raw_text)

            if not has_usable_text(cleaned_text):

                warnings.append(
                    f"Page {page_number}: "
                    "Insufficient extracted text."
                )

            pages.append({
                "page_number": page_number,
                "extraction_method": extraction_method,
                "character_count": len(cleaned_text),
                "raw_text": raw_text,
                "text": cleaned_text
            })

    methods = {
        page["extraction_method"]
        for page in pages
    }

    if len(methods) > 1:

        document_type = "MIXED"

    elif "OCR" in methods:

        document_type = "SCANNED"

    else:

        document_type = "DIGITAL"

    full_text = "\n\n".join(
        f"--- PAGE {page['page_number']} ---\n"
        f"{page['text']}"
        for page in pages
    )

    elapsed_time = perf_counter() - start_time

    return {
        "file_name": path.name,
        "file_hash": calculate_file_hash(path),
        "document_type": document_type,
        "page_count": len(pages),
        "character_count": sum(
            page["character_count"]
            for page in pages
        ),
        "processing_time_seconds": round(
            elapsed_time, 3
        ),
        "status": (
            "REVIEW_REQUIRED"
            if warnings
            else "EXTRACTED"
        ),
        "warnings": warnings,
        "pages": pages,
        "full_text": full_text
    }