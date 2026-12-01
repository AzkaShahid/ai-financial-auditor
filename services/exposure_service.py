from decimal import Decimal, ROUND_HALF_UP


ZERO = Decimal("0.00")


def money(value):

    return Decimal(str(value)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def calculate_invoice_exposure(intelligence):

    overpayment = ZERO
    underpayment = ZERO

    findings = intelligence.get(
        "financial_findings", []
    )

    for finding in findings:

        if finding["type"] != "TOTAL_MISMATCH":
            continue

        difference = money(
            finding["difference"]
        )

        if difference > 0:
            overpayment = difference

        elif difference < 0:
            underpayment = abs(difference)

        break

    duplicate = intelligence.get(
        "is_duplicate", False
    )

    quantity_exposure_pending = any(
        finding["type"] in {
            "RECEIVED_QUANTITY_EXCEEDED",
            "ORDER_QUANTITY_EXCEEDED",
            "ORDERED_QUANTITY_EXCEEDED"
        }
        for finding in findings
    )

    return {
        "currency": intelligence.get("currency"),
        "arithmetic_overpayment": str(overpayment),
        "arithmetic_underpayment": str(underpayment),
        "absolute_arithmetic_exposure": str(
            overpayment + underpayment
        ),
        "quantity_exposure_pending": (
            quantity_exposure_pending
        ),
        "is_duplicate": duplicate,
        "include_in_unique_exposure": (
            not duplicate
            and intelligence.get("status")
            != "INTELLIGENCE_SKIPPED"
        )
    }


def aggregate_exposure(reports):

    totals = {}

    for report in reports:

        exposure = report["financial_exposure"]

        if not exposure["include_in_unique_exposure"]:
            continue

        currency = exposure["currency"]

        if not currency:
            continue

        if currency not in totals:

            totals[currency] = {
                "overpayments": ZERO,
                "underpayments": ZERO
            }

        totals[currency]["overpayments"] += money(
            exposure["arithmetic_overpayment"]
        )

        totals[currency]["underpayments"] += money(
            exposure["arithmetic_underpayment"]
        )

    return {
        currency: {
            "overpayments": str(values["overpayments"]),
            "underpayments": str(values["underpayments"]),
            "absolute_exposure": str(
                values["overpayments"]
                + values["underpayments"]
            )
        }
        for currency, values in totals.items()
    }