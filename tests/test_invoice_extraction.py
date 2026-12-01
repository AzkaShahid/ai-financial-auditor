import json

from decimal import Decimal

import pytest

from pydantic import ValidationError

from schemas.invoice_schema import (
    ExtractedInvoice,
    InvoiceExtractionResult
)

from services.invoice_extractor import (
    extract_invoices,
    InvoiceExtractionError
)

from services.extraction_verifier import (
    verify_invoice
)

from services.audit_pipeline import (
    audit_document
)


@pytest.fixture
def sample_invoice():

    return {
        "invoice_id": "INV-002",
        "vendor": "Digital Systems Ltd",
        "invoice_date": "2026-11-21",
        "currency": "USD",
        "items": [
            {
                "description": "Software License",
                "quantity": 10,
                "unit_price": 150,
                "amount": 1500
            }
        ],
        "subtotal": 1500,
        "discount": 0,
        "tax_rate": 10,
        "tax_amount": 150,
        "total": 2000,
        "source_pages": [1]
    }


@pytest.fixture
def sample_document():

    text = """
    Digital Systems Ltd
    Invoice ID: INV-002
    Date: 2026-11-21
    Currency: USD

    Software License 10 150.00 1500.00

    Subtotal 1500.00
    Discount 0.00
    Tax Rate 10.00
    Tax Amount 150.00
    Total 2000.00
    """

    return {
        "file_name": "sample.pdf",
        "file_hash": "sample_hash",
        "document_type": "DIGITAL",
        "page_count": 1,
        "warnings": [],
        "pages": [
            {
                "page_number": 1,
                "text": text
            }
        ],
        "full_text": text
    }


def test_valid_invoice_schema(sample_invoice):

    invoice = ExtractedInvoice.model_validate(
        sample_invoice
    )

    assert invoice.total == Decimal("2000")

    assert invoice.items[0].quantity == (
        Decimal("10")
    )


def test_invalid_numeric_field(sample_invoice):

    sample_invoice["total"] = "invalid"

    with pytest.raises(ValidationError):

        ExtractedInvoice.model_validate(
            sample_invoice
        )


def test_missing_value_allowed(sample_invoice):

    sample_invoice["total"] = None

    invoice = ExtractedInvoice.model_validate(
        sample_invoice
    )

    assert invoice.total is None


def test_valid_source_verification(
    sample_invoice,
    sample_document
):

    invoice = ExtractedInvoice.model_validate(
        sample_invoice
    )

    warnings = verify_invoice(
        invoice,
        sample_document
    )

    assert warnings == []


def test_unsupported_value(
    sample_invoice,
    sample_document
):

    sample_invoice["total"] = 1650

    invoice = ExtractedInvoice.model_validate(
        sample_invoice
    )

    warnings = verify_invoice(
        invoice,
        sample_document
    )

    assert any(
        warning["type"] == "UNSUPPORTED_VALUE"
        and warning["field"] == "total"
        for warning in warnings
    )


def test_missing_financial_field(
    sample_invoice,
    sample_document
):

    sample_invoice["tax_rate"] = None

    invoice = ExtractedInvoice.model_validate(
        sample_invoice
    )

    warnings = verify_invoice(
        invoice,
        sample_document
    )

    assert any(
        warning["type"] == "MISSING_FIELD"
        and warning["field"] == "tax_rate"
        for warning in warnings
    )


def test_invalid_source_page(
    sample_invoice,
    sample_document
):

    sample_invoice["source_pages"] = [99]

    invoice = ExtractedInvoice.model_validate(
        sample_invoice
    )

    warnings = verify_invoice(
        invoice,
        sample_document
    )

    assert any(
        warning["type"] == "INVALID_SOURCE_PAGE"
        for warning in warnings
    )


def test_llm_extraction(
    sample_invoice,
    monkeypatch
):

    response = json.dumps({
        "invoices": [sample_invoice]
    })

    monkeypatch.setattr(
        "services.invoice_extractor."
        "generate_structured_response",
        lambda *args: response
    )

    result = extract_invoices(
        "Sample invoice text"
    )

    assert len(result.invoices) == 1

    assert result.invoices[0].invoice_id == (
        "INV-002"
    )


def test_llm_retry(
    sample_invoice,
    monkeypatch
):

    responses = iter([
        "Invalid JSON",
        json.dumps({
            "invoices": [sample_invoice]
        })
    ])

    monkeypatch.setattr(
        "services.invoice_extractor."
        "generate_structured_response",
        lambda *args: next(responses)
    )

    result = extract_invoices(
        "Sample invoice text"
    )

    assert len(result.invoices) == 1


def test_empty_document():

    with pytest.raises(InvoiceExtractionError):

        extract_invoices("")


def test_multiple_invoice_schema(
    sample_invoice
):

    second_invoice = {
        **sample_invoice,
        "invoice_id": "INV-003",
        "source_pages": [2]
    }

    result = (
        InvoiceExtractionResult.model_validate({
            "invoices": [
                sample_invoice,
                second_invoice
            ]
        })
    )

    assert len(result.invoices) == 2


def test_end_to_end_audit(
    sample_invoice,
    sample_document,
    monkeypatch
):

    monkeypatch.setattr(
        "services.audit_pipeline.process_document",
        lambda path: sample_document
    )

    extraction = (
        InvoiceExtractionResult.model_validate({
            "invoices": [sample_invoice]
        })
    )

    monkeypatch.setattr(
        "services.audit_pipeline.extract_invoices",
        lambda text: extraction
    )

    result = audit_document("sample.pdf")

    invoice = result["invoices"][0]

    assert invoice["risk_level"] == "High"

    assert invoice[
        "financial_validation_performed"
    ] is True

    assert invoice["findings"][0]["type"] == (
        "TOTAL_MISMATCH"
    )

    assert invoice["findings"][0]["difference"] == (
        Decimal("350.00")
    )


def test_unverified_invoice_not_audited(
    sample_invoice,
    sample_document,
    monkeypatch
):

    sample_invoice["total"] = None

    monkeypatch.setattr(
        "services.audit_pipeline.process_document",
        lambda path: sample_document
    )

    extraction = (
        InvoiceExtractionResult.model_validate({
            "invoices": [sample_invoice]
        })
    )

    monkeypatch.setattr(
        "services.audit_pipeline.extract_invoices",
        lambda text: extraction
    )

    result = audit_document("sample.pdf")

    invoice = result["invoices"][0]

    assert invoice["status"] == (
        "EXTRACTION_REVIEW_REQUIRED"
    )

    assert invoice["risk_level"] is None

    assert invoice[
        "financial_validation_performed"
    ] is False