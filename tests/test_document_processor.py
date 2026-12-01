import pytest
import pymupdf

from services.text_processor import normalize_text

from services.pdf_service import (
    validate_pdf,
    has_usable_text
)

from services.document_processor import (
    calculate_file_hash,
    process_document
)


def test_normalize_text():

    text = "  Invoice   ID: 1001 \r\n\r\n\r\nTotal: $500  "

    result = normalize_text(text)

    assert result == (
        "Invoice ID: 1001\n\nTotal: $500"
    )


def test_empty_text():

    assert normalize_text("") == ""


def test_usable_text():

    text = (
        "Invoice number 1001. Vendor TechNova Solutions. "
        "Total amount payable is 500 dollars."
    )

    assert has_usable_text(text) is True


def test_insufficient_text():

    assert has_usable_text("ABC") is False


def test_missing_pdf(tmp_path):

    path = tmp_path / "missing.pdf"

    with pytest.raises(FileNotFoundError):

        validate_pdf(path)


def test_invalid_file_extension(tmp_path):

    path = tmp_path / "invoice.txt"

    path.write_text("Sample invoice")

    with pytest.raises(ValueError):

        validate_pdf(path)


def test_file_hash(tmp_path):

    first = tmp_path / "first.pdf"
    second = tmp_path / "second.pdf"

    first.write_bytes(b"sample document")
    second.write_bytes(b"sample document")

    assert calculate_file_hash(first) == (
        calculate_file_hash(second)
    )

    second.write_bytes(b"modified document")

    assert calculate_file_hash(first) != (
        calculate_file_hash(second)
    )


def test_digital_pdf_processing(tmp_path):

    path = tmp_path / "invoice.pdf"

    with pymupdf.open() as document:

        page = document.new_page()

        page.insert_text(
            (50, 50),
            "Invoice 1001 from TechNova Solutions"
        )

        page.insert_text(
            (50, 80),
            "Total amount payable: 500 dollars"
        )

        document.save(path)

    result = process_document(path)

    assert result["document_type"] == "DIGITAL"
    assert result["page_count"] == 1
    assert result["status"] == "EXTRACTED"

    assert "Invoice 1001" in result["full_text"]

    assert (
        result["pages"][0]["extraction_method"]
        == "DIRECT"
    )


def test_ocr_fallback(tmp_path, monkeypatch):

    path = tmp_path / "scanned.pdf"

    with pymupdf.open() as document:

        document.new_page()
        document.save(path)

    monkeypatch.setattr(
        "services.document_processor.extract_text_with_ocr",
        lambda image: (
            "Invoice 1002 from Global Office Supplies. "
            "Total amount payable is 800 dollars."
        )
    )

    result = process_document(path)

    assert result["document_type"] == "SCANNED"

    assert (
        result["pages"][0]["extraction_method"]
        == "OCR"
    )

    assert "Invoice 1002" in result["full_text"]