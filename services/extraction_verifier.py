import re

from decimal import Decimal


REQUIRED_TEXT_FIELDS = [
    "invoice_id",
    "vendor",
    "invoice_date",
    "currency"
]

REQUIRED_NUMERIC_FIELDS = [
    "subtotal",
    "discount",
    "tax_rate",
    "tax_amount",
    "total"
]


def normalize_for_comparison(text):

    return " ".join(
        text.casefold().split()
    )


def extract_numeric_values(text):

    matches = re.findall(
        r"(?<!\w)[+-]?\d[\d,]*(?:\.\d+)?",
        text
    )

    values = set()

    for match in matches:

        try:

            values.add(
                Decimal(match.replace(",", ""))
            )

        except Exception:
            continue

    return values


def create_warning(
    warning_type,
    field,
    description
):

    return {
        "type": warning_type,
        "field": field,
        "description": description
    }


def verify_invoice(invoice, document):

    warnings = []

    page_map = {
        page["page_number"]: page["text"]
        for page in document["pages"]
    }

    valid_pages = []

    for page_number in invoice.source_pages:

        if page_number not in page_map:

            warnings.append(
                create_warning(
                    "INVALID_SOURCE_PAGE",
                    "source_pages",
                    f"Page {page_number} does not exist."
                )
            )

        else:

            valid_pages.append(
                page_map[page_number]
            )

    source_text = "\n".join(valid_pages)

    normalized_source = (
        normalize_for_comparison(source_text)
    )

    numeric_values = extract_numeric_values(
        source_text
    )

    for field in REQUIRED_TEXT_FIELDS:

        value = getattr(invoice, field)

        if value is None or not value.strip():

            warnings.append(
                create_warning(
                    "MISSING_FIELD",
                    field,
                    f"{field} is missing."
                )
            )

        elif (
            normalize_for_comparison(value)
            not in normalized_source
        ):

            warnings.append(
                create_warning(
                    "UNSUPPORTED_VALUE",
                    field,
                    f"{value} was not found in source text."
                )
            )

    for field in REQUIRED_NUMERIC_FIELDS:

        value = getattr(invoice, field)

        if value is None:

            warnings.append(
                create_warning(
                    "MISSING_FIELD",
                    field,
                    f"{field} is missing."
                )
            )

        elif value not in numeric_values:

            warnings.append(
                create_warning(
                    "UNSUPPORTED_VALUE",
                    field,
                    f"{value} was not found in source text."
                )
            )

    if not invoice.items:

        warnings.append(
            create_warning(
                "MISSING_ITEMS",
                "items",
                "No invoice line items were extracted."
            )
        )

    for index, item in enumerate(invoice.items):

        prefix = f"items[{index}]"

        if not item.description:

            warnings.append(
                create_warning(
                    "MISSING_FIELD",
                    f"{prefix}.description",
                    "Item description is missing."
                )
            )

        elif (
            normalize_for_comparison(
                item.description
            )
            not in normalized_source
        ):

            warnings.append(
                create_warning(
                    "UNSUPPORTED_VALUE",
                    f"{prefix}.description",
                    "Description not found in source."
                )
            )

        for field in [
            "quantity",
            "unit_price",
            "amount"
        ]:

            value = getattr(item, field)

            if value is None:

                warnings.append(
                    create_warning(
                        "MISSING_FIELD",
                        f"{prefix}.{field}",
                        f"{field} is missing."
                    )
                )

            elif value not in numeric_values:

                warnings.append(
                    create_warning(
                        "UNSUPPORTED_VALUE",
                        f"{prefix}.{field}",
                        f"{value} not found in source."
                    )
                )

    return warnings