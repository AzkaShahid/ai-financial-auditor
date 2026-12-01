from pydantic import ValidationError

from config import LLM_MAX_ATTEMPTS

from prompts.invoice_prompt import (
    SYSTEM_PROMPT,
    build_extraction_prompt
)

from schemas.invoice_schema import (
    InvoiceExtractionResult
)

from services.llm_service import (
    generate_structured_response
)


class InvoiceExtractionError(Exception):
    pass


def extract_invoices(document_text):

    if not document_text.strip():

        raise InvoiceExtractionError(
            "Document contains no extracted text."
        )

    base_prompt = build_extraction_prompt(
        document_text
    )

    user_prompt = base_prompt

    last_error = None

    for attempt in range(
        1, LLM_MAX_ATTEMPTS + 1
    ):

        print(
            f"LLM extraction attempt "
            f"{attempt}/{LLM_MAX_ATTEMPTS}"
        )

        try:

            raw_response = (
                generate_structured_response(
                    SYSTEM_PROMPT,
                    user_prompt
                )
            )

            result = (
                InvoiceExtractionResult
                .model_validate_json(raw_response)
            )

            return result

        except ValidationError as error:

            last_error = error

            user_prompt = (
                base_prompt
                + "\n\nYour previous response failed "
                  "schema validation. Return a complete "
                  "response matching the required schema."
            )

        except Exception as error:

            raise InvoiceExtractionError(
                f"LLM request failed: {error}"
            ) from error

    raise InvoiceExtractionError(
        "Unable to produce a valid extraction "
        "after the allowed attempts."
    ) from last_error