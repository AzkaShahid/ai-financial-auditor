import json

from config import DOCUMENTS_DIR, EXTRACTED_DIR

from services.document_processor import process_document


def main():

    pdf_files = sorted(
        DOCUMENTS_DIR.glob("*.pdf")
    )

    successful = 0
    review_required = 0
    failed = 0

    if not pdf_files:

        print("No PDF documents found.")

        return

    for file_path in pdf_files:

        print("\n" + "=" * 55)
        print(f"Processing: {file_path.name}")

        try:

            result = process_document(file_path)

            output_path = (
                EXTRACTED_DIR /
                f"{file_path.stem}.json"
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
                    ensure_ascii=False
                )

            print(f"Document Type: {result['document_type']}")
            print(f"Pages: {result['page_count']}")
            print(f"Characters: {result['character_count']}")
            print(f"Status: {result['status']}")

            print(
                f"Processing Time: "
                f"{result['processing_time_seconds']}s"
            )

            for page in result["pages"]:

                print(
                    f"Page {page['page_number']}: "
                    f"{page['extraction_method']}"
                )

            for warning in result["warnings"]:
                print(f"Warning: {warning}")

            print("\nExtracted Text:")
            print(result["full_text"])

            print(f"\nSaved: {output_path.name}")

            if result["status"] == "EXTRACTED":
                successful += 1
            else:
                review_required += 1

        except Exception as error:

            failed += 1

            print(f"Processing failed: {error}")

    print("\n========== PROCESSING SUMMARY ==========")

    print(f"Total Documents: {len(pdf_files)}")
    print(f"Successfully Extracted: {successful}")
    print(f"Review Required: {review_required}")
    print(f"Failed: {failed}")


if __name__ == "__main__":
    main()