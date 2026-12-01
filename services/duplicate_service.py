import re

from decimal import Decimal

from rapidfuzz import fuzz
from sqlalchemy import select

from database.models import Invoice


def normalize_invoice_number(value):

    return re.sub(
        r"[^A-Z0-9]",
        "",
        value.upper()
    )


def detect_duplicate(
    session,
    vendor_id,
    invoice_data
):

    invoice_number = normalize_invoice_number(
        invoice_data["invoice_id"]
    )

    existing = session.scalar(
        select(Invoice).where(
            Invoice.vendor_id == vendor_id,
            Invoice.normalized_invoice_number
            == invoice_number
        )
    )

    if existing:

        findings = [{
            "type": "DUPLICATE_INVOICE",
            "severity": "High",
            "description": (
                f"Invoice {existing.invoice_number} "
                "already exists for this vendor."
            )
        }]

        if existing.payment_status == "PAID":

            findings.append({
                "type": "ALREADY_PAID_INVOICE",
                "severity": "High",
                "description": (
                    "This invoice has already been paid."
                )
            })

        if (
            existing.total
            != Decimal(str(invoice_data["total"]))
            or existing.currency
            != invoice_data["currency"]
        ):

            findings.append({
                "type": "DUPLICATE_VALUE_CONFLICT",
                "severity": "High",
                "description": (
                    "Duplicate invoice has a different "
                    "total or currency."
                )
            })

        return existing, findings

    candidates = session.scalars(
        select(Invoice).where(
            Invoice.vendor_id == vendor_id,
            Invoice.currency
            == invoice_data["currency"],
            Invoice.total
            == Decimal(str(invoice_data["total"]))
        )
    ).all()

    findings = []

    for candidate in candidates:

        similarity = fuzz.ratio(
            invoice_number,
            candidate.normalized_invoice_number
        )

        if similarity >= 85:

            findings.append({
                "type": "POSSIBLE_DUPLICATE",
                "severity": "Medium",
                "description": (
                    f"Possible duplicate of "
                    f"{candidate.invoice_number}. "
                    f"Similarity: {similarity:.2f}"
                )
            })

    return None, findings