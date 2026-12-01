import json

from decimal import Decimal

from config import (
    DOCUMENTS_DIR,
    AUDITS_DIR
)

from services.audit_pipeline import (
    audit_document
)


def serialize_value(value):

    if isinstance(value, Decimal):

        return str(value)

    raise TypeError(
        f"Unsupported type: {type(value)}"
    )


def main():

    pdf_files = sorted(
        DOCUMENTS_DIR.glob("*.pdf")
    )

    total_invoices = 0
    passed = 0
    financial_review = 0
    extraction_review = 0
    failed_documents = 0
    document_review = 0

    if not pdf_files:

        print("No PDF documents found.")

        return

    for file_path in pdf_files:

        print("\n" + "=" * 60)

        print(
            f"Auditing Document: {file_path.name}"
        )

        try:

            result = audit_document(file_path)

            output_path = (
                AUDITS_DIR /
                f"{file_path.stem}_audit.json"
            )

            with open(
                output_path,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    result,
                    file,
                    indent=4,
                    ensure_ascii=False,
                    default=serialize_value
                )

            print(
                f"Document Type: "
                f"{result['document_type']}"
            )

            print(
                f"Invoices Found: "
                f"{result['invoice_count']}"
            )

            print(
                f"Document Status: "
                f"{result['document_status']}"
            )

            print(
                f"Processing Time: "
                f"{result['processing_time_seconds']}s"
            )

            if (
                result["document_status"]
                == "REVIEW_REQUIRED"
            ):

                document_review += 1

            for warning in result[
                "document_warnings"
            ]:

                print(f"Document Warning: {warning}")

            for invoice in result["invoices"]:

                total_invoices += 1

                print("\n" + "-" * 45)

                print(
                    f"Invoice: {invoice['invoice_id']}"
                )

                print(
                    f"Vendor: {invoice['vendor']}"
                )

                print(
                    f"Source Pages: "
                    f"{invoice['source_pages']}"
                )

                print(
                    f"Risk Level: "
                    f"{invoice['risk_level']}"
                )

                print(
                    f"Status: {invoice['status']}"
                )

                if invoice["status"] == "PASSED":

                    passed += 1

                elif (
                    invoice["status"]
                    == "EXTRACTION_REVIEW_REQUIRED"
                ):

                    extraction_review += 1

                else:

                    financial_review += 1

                for warning in invoice[
                    "extraction_warnings"
                ]:

                    print(
                        f"Extraction Warning: "
                        f"{warning['description']}"
                    )

                for finding in invoice["findings"]:

                    print(
                        f"Finding: {finding['type']}"
                    )

                    print(
                        f"Expected: "
                        f"{finding['expected']}"
                    )

                    print(
                        f"Actual: {finding['actual']}"
                    )

                    print(
                        f"Difference: "
                        f"{finding['difference']}"
                    )

            print(f"\nSaved: {output_path.name}")

        except Exception as error:

            failed_documents += 1

            print(f"Audit failed: {error}")

    print("\n========== AI AUDIT SUMMARY ==========")

    print(f"Total Documents: {len(pdf_files)}")
    print(f"Total Invoice Occurrences: {total_invoices}")
    print(f"Passed Invoices: {passed}")
    print(f"Financial Review: {financial_review}")
    print(f"Extraction Review: {extraction_review}")
    print(f"Documents Requiring Review: {document_review}")
    print(f"Failed Documents: {failed_documents}")


if __name__ == "__main__":
    main()