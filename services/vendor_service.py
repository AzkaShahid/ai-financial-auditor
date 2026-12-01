import re
import unicodedata

from rapidfuzz import fuzz
from sqlalchemy import select

from database.models import Vendor


def normalize_name(value):

    value = unicodedata.normalize(
        "NFKC",
        value
    ).casefold()

    value = re.sub(
        r"[^\w\s]",
        " ",
        value
    )

    return " ".join(value.split())


def verify_vendor(session, vendor_name):

    normalized = normalize_name(
        vendor_name or ""
    )

    vendor = session.scalar(
        select(Vendor).where(
            Vendor.normalized_name == normalized
        )
    )

    if vendor:

        if not vendor.is_active:

            return vendor, [{
                "type": "INACTIVE_VENDOR",
                "severity": "High",
                "description": (
                    f"Vendor {vendor.name} is inactive."
                )
            }]

        return vendor, []

    vendors = session.scalars(
        select(Vendor)
    ).all()

    best_vendor = None
    best_score = 0

    for candidate in vendors:

        score = fuzz.ratio(
            normalized,
            candidate.normalized_name
        )

        if score > best_score:

            best_score = score
            best_vendor = candidate

    if best_vendor and best_score >= 85:

        return None, [{
            "type": "POSSIBLE_VENDOR_MATCH",
            "severity": "Medium",
            "description": (
                f"Unverified vendor: {vendor_name}. "
                f"Possible match: {best_vendor.name}. "
                f"Similarity: {best_score:.2f}"
            )
        }]

    return None, [{
        "type": "UNKNOWN_VENDOR",
        "severity": "High",
        "description": (
            f"Vendor {vendor_name} is not registered."
        )
    }]