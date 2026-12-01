from decimal import Decimal

from sqlalchemy import select

from database.models import (
    Invoice,
    InvoiceOccurrence,
    AuditRecord
)

from services.vendor_service import verify_vendor

from services.duplicate_service import (
    detect_duplicate,
    normalize_invoice_number
)

from services.matching_service import (
    three_way_match
)

from services.risk_engine import assess_risk


def reconcile_invoice(
    session,
    document,
    audit,
    source_index,
    po_number=None
):

    existing_occurrence = session.scalar(
        select(InvoiceOccurrence).where(
            InvoiceOccurrence.file_hash
            == document["file_hash"],
            InvoiceOccurrence.source_index
            == source_index
        )
    )

    if existing_occurrence:

        return {
            "invoice_id": audit["invoice_id"],
            "status": "ALREADY_PROCESSED",
            "risk_level": None,
            "findings": [],
            "is_duplicate": False
        }

    occurrence = InvoiceOccurrence(
        invoice_id=None,
        file_name=document["file_name"],
        file_hash=document["file_hash"],
        source_index=source_index,
        source_pages=audit["source_pages"]
    )

    session.add(occurrence)
    session.flush()

    invoice_data = audit["invoice_data"]

    findings = list(audit["findings"])

    result = {
        "invoice_id": audit["invoice_id"],
        "vendor": audit["vendor"],
        "currency": audit["currency"],
        "purchase_order": po_number,
        "source_pages": audit["source_pages"],
        "invoice_data": invoice_data,
        "extraction_warnings": audit["extraction_warnings"],
        "is_duplicate": False,
        "findings": findings
    }

    if not audit["financial_validation_performed"]:

        result["status"] = (
            "EXTRACTION_REVIEW_REQUIRED"
        )

        result["risk_level"] = None

    else:

        vendor, vendor_findings = verify_vendor(
            session,
            invoice_data["vendor"]
        )

        findings.extend(vendor_findings)

        if vendor and vendor.is_active:

            existing_invoice, duplicate_findings = (
                detect_duplicate(
                    session,
                    vendor.id,
                    invoice_data
                )
            )

            findings.extend(duplicate_findings)

            if existing_invoice:

                occurrence.invoice_id = (
                    existing_invoice.id
                )

                result["is_duplicate"] = True

            else:

                matching_findings = three_way_match(
                    session,
                    vendor.id,
                    invoice_data,
                    po_number
                )

                findings.extend(matching_findings)

                invoice = Invoice(
                    vendor_id=vendor.id,
                    invoice_number=invoice_data["invoice_id"],
                    normalized_invoice_number=(
                        normalize_invoice_number(
                            invoice_data["invoice_id"]
                        )
                    ),
                    currency=invoice_data["currency"],
                    total=Decimal(
                        str(invoice_data["total"])
                    ),
                    invoice_data=invoice_data,
                    payment_status="UNPAID"
                )

                session.add(invoice)
                session.flush()

                occurrence.invoice_id = invoice.id

        result["risk_level"] = assess_risk(
            findings
        )

        result["status"] = (
            "REVIEW_REQUIRED"
            if findings
            else "PASSED"
        )

    record = AuditRecord(
        occurrence_id=occurrence.id,
        risk_level=result["risk_level"],
        status=result["status"],
        report=result
    )

    session.add(record)
    session.flush()

    return result