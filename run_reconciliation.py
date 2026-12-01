import json

from decimal import Decimal

from config import (
    BASE_DIR,
    AUDITS_DIR
)

from database.connection import (
    SessionLocal,
    initialize_database
)

from services.reconciliation_service import (
    reconcile_invoice
)


RECONCILED_DIR = (
    BASE_DIR / "data" / "reconciled"
)

RECONCILED_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# Manually confirmed links for synthetic test data.
# Do not use this hardcoded approach for real invoices.

CONFIRMED_PO_LINKS = {
    ("TechNova Solutions", "INV-001"): "PO-1001",
    ("Digital Systems Ltd", "INV-002"): "PO-1002"
}


def main():

    initialize_database()

    files = sorted(
        AUDITS_DIR.glob("*_audit.json")
    )

    if not files:

        print("No Day 3 audit reports found.")
        return

    summary = {
        "processed": 0,
        "passed": 0,
        "review_required": 0,
        "duplicates": 0,
        "already_processed": 0,
        "failed_documents": 0
    }

    unique_overpayments = Decimal("0.00")

    for file_path in files:

        print("\n" + "=" * 60)

        print(f"Reconciling: {file_path.name}")

        try:

            with open(
                file_path,
                encoding="utf-8"
            ) as file:

                document = json.load(file)

            results = []

            with SessionLocal.begin() as session:

                for index, audit in enumerate(
                    document["invoices"],
                    start=1
                ):

                    po_number = CONFIRMED_PO_LINKS.get(
                        (
                            audit["vendor"],
                            audit["invoice_id"]
                        )
                    )

                    result = reconcile_invoice(
                        session,
                        document,
                        audit,
                        index,
                        po_number
                    )

                    results.append(result)

            for result in results:

                print("\nInvoice:", result["invoice_id"])
                print("Status:", result["status"])
                print("Risk:", result["risk_level"])

                if result["status"] == "ALREADY_PROCESSED":

                    summary["already_processed"] += 1
                    continue

                summary["processed"] += 1

                if result["status"] == "PASSED":

                    summary["passed"] += 1

                else:

                    summary["review_required"] += 1

                if result["is_duplicate"]:

                    summary["duplicates"] += 1

                for finding in result["findings"]:

                    print(
                        f"Finding: {finding['type']}"
                    )

                    print(finding["description"])

                    if (
                        not result["is_duplicate"]
                        and result["currency"] == "USD"
                        and finding["type"] == "TOTAL_MISMATCH"
                    ):

                        difference = Decimal(
                            str(finding["difference"])
                        )

                        if difference > 0:

                            unique_overpayments += difference

            output_path = (
                RECONCILED_DIR /
                f"{file_path.stem}_reconciled.json"
            )

            # Preserve existing reports on identical reruns.
            if any(
                result["status"] != "ALREADY_PROCESSED"
                for result in results
            ):

                with open(
                    output_path,
                    "w",
                    encoding="utf-8"
                ) as file:

                    json.dump(
                        results,
                        file,
                        indent=4,
                        ensure_ascii=False
                    )

        except Exception as error:

            summary["failed_documents"] += 1

            print(f"Reconciliation failed: {error}")

    print("\n========== RECONCILIATION SUMMARY ==========")

    for key, value in summary.items():

        print(
            f"{key.replace('_', ' ').title()}: {value}"
        )

    print(
        "New unique potential overpayments (USD): "
        f"{unique_overpayments:.2f}"
    )


if __name__ == "__main__":
    main()