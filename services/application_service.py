import json

from sqlalchemy import select

from database.connection import SessionLocal

from database.models import (
    InvoiceOccurrence,
    IntelligenceAssessment,
    AuditRecord
)

from services.audit_pipeline import audit_document

from services.document_processor import (
    calculate_file_hash
)

from services.reconciliation_service import (
    reconcile_invoice
)

from services.intelligence_service import (
    analyze_invoice_intelligence
)

from services.assessment_service import (
    save_assessment,
    serialize_assessment,
    ASSESSMENT_VERSION
)

from services.automation_service import (
    notify_high_risk
)


def json_safe(value):

    return json.loads(
        json.dumps(value, default=str)
    )


def build_intelligence(reconciliation):

    intelligence = analyze_invoice_intelligence(
        reconciliation
    )

    # Preserve information even when extraction
    # verification prevents further assessment.

    return {
        "invoice_id": reconciliation.get("invoice_id"),
        "vendor": reconciliation.get("vendor"),
        "currency": reconciliation.get("currency"),
        "financial_findings": reconciliation.get(
            "findings", []
        ),
        "is_duplicate": reconciliation.get(
            "is_duplicate", False
        ),
        "existing_risk_level": reconciliation.get(
            "risk_level"
        ),
        **intelligence
    }


def process_invoice_document(
    file_path,
    confirmed_po_links=None
):

    confirmed_po_links = confirmed_po_links or {}

    file_hash = calculate_file_hash(file_path)

    # Reuse already processed documents.

    with SessionLocal() as session:

        occurrences = session.scalars(
            select(InvoiceOccurrence).where(
                InvoiceOccurrence.file_hash == file_hash
            )
        ).all()

        if occurrences:

            reports = []

            for occurrence in occurrences:

                assessment = session.scalar(
                    select(IntelligenceAssessment).where(
                        IntelligenceAssessment.occurrence_id
                        == occurrence.id,
                        IntelligenceAssessment.assessment_version
                        == ASSESSMENT_VERSION
                    )
                )

                if assessment is None:

                    audit = session.scalar(
                        select(AuditRecord)
                        .where(
                            AuditRecord.occurrence_id
                            == occurrence.id
                        )
                        .order_by(AuditRecord.id.desc())
                        .limit(1)
                    )

                    if audit is None:
                        raise RuntimeError(
                            "Missing reconciliation record."
                        )

                    intelligence = build_intelligence(
                        audit.report
                    )

                    assessment = save_assessment(
                        session,
                        occurrence.id,
                        intelligence
                    )

                reports.append(
                    serialize_assessment(assessment)
                )

            session.commit()

            return {
                "status": "ALREADY_PROCESSED",
                "file_hash": file_hash,
                "assessments": reports
            }

    # New document: OCR and LLM extraction.

    document = json_safe(
        audit_document(file_path)
    )

    reports = []

    with SessionLocal.begin() as session:

        for index, audit in enumerate(
            document["invoices"],
            start=1
        ):

            po_number = confirmed_po_links.get(
                audit["invoice_id"]
            )

            reconciliation = reconcile_invoice(
                session,
                document,
                audit,
                index,
                po_number
            )

            occurrence = session.scalar(
                select(InvoiceOccurrence).where(
                    InvoiceOccurrence.file_hash
                    == document["file_hash"],
                    InvoiceOccurrence.source_index
                    == index
                )
            )

            if reconciliation["status"] == (
                "ALREADY_PROCESSED"
            ):

                existing_audit = session.scalar(
                    select(AuditRecord)
                    .where(
                        AuditRecord.occurrence_id
                        == occurrence.id
                    )
                    .order_by(AuditRecord.id.desc())
                    .limit(1)
                )

                reconciliation = existing_audit.report

            intelligence = build_intelligence(
                reconciliation
            )

            assessment = save_assessment(
                session,
                occurrence.id,
                intelligence
            )

            reports.append(
                serialize_assessment(assessment)
            )

    # Notify only after the database transaction commits.

    for report in reports:

        report["automation"] = notify_high_risk(
            report
        )

    requires_review = (
        not reports
        or bool(document.get("document_warnings"))
        or any(
            report["status"] == "REVIEW_REQUIRED"
            for report in reports
        )
    )

    return {
        "status": (
            "REVIEW_REQUIRED"
            if requires_review
            else "PROCESSED"
        ),
        "file_hash": document["file_hash"],
        "document_warnings": document.get(
            "document_warnings", []
        ),
        "assessments": reports
    }