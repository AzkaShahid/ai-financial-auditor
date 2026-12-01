from time import perf_counter

from config import OLLAMA_MODEL

from services.document_processor import (
    process_document
)

from services.invoice_extractor import (
    extract_invoices
)

from services.extraction_verifier import (
    verify_invoice
)

from services.financial_validator import (
    audit_invoice
)

from services.risk_engine import (
    assess_risk,
    determine_audit_status
)


def audit_document(file_path):

    start_time = perf_counter()

    # Stage 1: PDF and OCR processing

    document = process_document(file_path)

    # Stage 2: LLM extraction

    extraction = extract_invoices(
        document["full_text"]
    )

    audit_results = []

    # Stage 3: Verify each extracted invoice

    for invoice in extraction.invoices:

        extraction_warnings = verify_invoice(
            invoice,
            document
        )

        invoice_data = invoice.model_dump(
            mode="python"
        )

        result = {
            "invoice_id": invoice.invoice_id,
            "vendor": invoice.vendor,
            "currency": invoice.currency,
            "source_pages": invoice.source_pages,
            "invoice_data": invoice_data,
            "extraction_warnings": extraction_warnings,
            "findings": [],
            "risk_level": None,
            "financial_validation_performed": False
        }

        # Do not audit unverified or incomplete data

        if (
            extraction_warnings
            or document["warnings"]
        ):

            result["status"] = (
                "EXTRACTION_REVIEW_REQUIRED"
            )

        else:

            # Stage 4: Financial validation

            findings = audit_invoice(
                invoice_data
            )

            # Stage 5: Risk assessment

            result["findings"] = findings

            result["risk_level"] = assess_risk(
                findings
            )

            result["status"] = (
                determine_audit_status(findings)
            )

            result[
                "financial_validation_performed"
            ] = True

        audit_results.append(result)

    document_warnings = list(
        document["warnings"]
    )

    if not audit_results:

        document_warnings.append(
            "No invoices were extracted."
        )

    if (
        document_warnings
        or any(
            result["status"] != "PASSED"
            for result in audit_results
        )
    ):

        document_status = "REVIEW_REQUIRED"

    else:

        document_status = "PASSED"

    elapsed_time = (
        perf_counter() - start_time
    )

    return {
        "file_name": document["file_name"],
        "file_hash": document["file_hash"],
        "document_type": document["document_type"],
        "page_count": document["page_count"],
        "llm_model": OLLAMA_MODEL,
        "invoice_count": len(audit_results),
        "document_status": document_status,
        "document_warnings": document_warnings,
        "processing_time_seconds": round(
            elapsed_time, 3
        ),
        "invoices": audit_results
    }