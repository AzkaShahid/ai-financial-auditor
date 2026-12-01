import sys
import json

from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from sqlalchemy import select

from config import AUDITS_DIR, INTELLIGENCE_DIR

from database.connection import (
    SessionLocal,
    initialize_database
)

from database.models import (
    InvoiceOccurrence,
    AuditRecord
)

from services.assessment_service import (
    save_assessment
)


def main():

    initialize_database()

    files = sorted(
        INTELLIGENCE_DIR.glob("*_intelligence.json")
    )

    if not files:
        print("No intelligence reports found.")
        return

    count = 0

    for file_path in files:

        audit_name = file_path.name.replace(
            "_reconciled_intelligence.json",
            ".json"
        )

        audit_path = AUDITS_DIR / audit_name

        with open(
            audit_path,
            encoding="utf-8"
        ) as file:

            document = json.load(file)

        with open(
            file_path,
            encoding="utf-8"
        ) as file:

            reports = json.load(file)

        with SessionLocal.begin() as session:

            occurrences = session.scalars(
                select(InvoiceOccurrence)
                .where(
                    InvoiceOccurrence.file_hash
                    == document["file_hash"]
                )
                .order_by(
                    InvoiceOccurrence.source_index
                )
            ).all()

            if len(occurrences) != len(reports):

                raise ValueError(
                    f"Occurrence count mismatch: "
                    f"{file_path.name}"
                )

            for occurrence, report in zip(
                occurrences,
                reports
            ):

                audit = session.scalar(
                    select(AuditRecord)
                    .where(
                        AuditRecord.occurrence_id
                        == occurrence.id
                    )
                    .order_by(AuditRecord.id.desc())
                    .limit(1)
                )

                if (
                    audit is None
                    or audit.report["invoice_id"]
                    != report["invoice_id"]
                ):

                    raise ValueError(
                        "Invoice identity mismatch."
                    )

                assessment = save_assessment(
                    session,
                    occurrence.id,
                    report
                )

                print(
                    report["invoice_id"],
                    "| Score:", assessment.risk_score,
                    "| Risk:", assessment.risk_level,
                    "| Status:", assessment.status
                )

                count += 1

    print(
        f"\nAssessments imported or reused: {count}"
    )


if __name__ == "__main__":
    main()