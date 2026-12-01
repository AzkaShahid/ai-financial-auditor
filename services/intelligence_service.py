from services.anomaly_service import (
    detect_anomaly
)

from services.policy_service import (
    evaluate_policy_compliance
)


def analyze_invoice_intelligence(
    reconciliation_result
):

    invoice = reconciliation_result[
        "invoice_data"
    ]

    findings = reconciliation_result.get(
        "findings",
        []
    )

    if (
        reconciliation_result["status"]
        == "EXTRACTION_REVIEW_REQUIRED"
    ):

        return {
            "invoice_id": invoice["invoice_id"],
            "status": "INTELLIGENCE_SKIPPED",
            "reason": (
                "Invoice extraction requires "
                "human verification."
            )
        }

    anomaly_result = detect_anomaly(
        invoice
    )

    policy_result = evaluate_policy_compliance(
        invoice,
        findings,
        anomaly_result
    )

    requires_review = (
        reconciliation_result["status"]
        != "PASSED"

        or anomaly_result["status"]
        != "NORMAL"

        or policy_result["status"]
        != "NO_CONCERNS_IDENTIFIED"
    )

    return {
        "invoice_id": invoice["invoice_id"],
        "vendor": invoice["vendor"],
        "currency": invoice["currency"],
        "invoice_total": invoice["total"],

        "reconciliation_status": (
            reconciliation_result["status"]
        ),

        "existing_risk_level": (
            reconciliation_result["risk_level"]
        ),

        "is_duplicate": reconciliation_result.get(
            "is_duplicate",
            False
        ),

        "financial_findings": findings,

        "anomaly_detection": anomaly_result,

        "policy_assessment": policy_result,

        "status": (
            "REVIEW_REQUIRED"
            if requires_review
            else "NO_NEW_CONCERNS_IDENTIFIED"
        )
    }