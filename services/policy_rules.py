from decimal import Decimal


FINDING_POLICY_MAP = {
    "DUPLICATE_INVOICE": "PAY-001",

    "TOTAL_MISMATCH": "PAY-002",
    "SUBTOTAL_MISMATCH": "PAY-002",
    "TAX_MISMATCH": "PAY-002",
    "LINE_ITEM_MISMATCH": "PAY-002",

    "RECEIVED_QUANTITY_EXCEEDED": "PROC-002",
    "ORDERED_QUANTITY_EXCEEDED": "PROC-002"
}


def evaluate_policy_rules(
    invoice,
    findings,
    anomaly_result
):

    results = []

    for finding in findings:

        finding_type = finding["type"]

        policy_id = FINDING_POLICY_MAP.get(
            finding_type
        )

        if policy_id is None:
            continue

        results.append({
            "policy_id": policy_id,
            "status": "REVIEW_REQUIRED",
            "evidence": finding_type,
            "explanation": finding["description"],
            "recommended_action": (
                "Resolve the audit finding "
                "before payment."
            )
        })

    total = Decimal(str(invoice["total"]))

    if (
        invoice["currency"] == "USD"
        and total > Decimal("10000")
    ):

        results.append({
            "policy_id": "PROC-004",
            "status": "APPROVAL_REQUIRED",
            "evidence": f"Invoice total: {total} USD",
            "explanation": (
                f"The invoice total of {total} USD "
                "exceeds the 10000 USD approval "
                "threshold."
            ),
            "recommended_action": (
                "Confirm finance management approval."
            )
        })

    if anomaly_result.get("is_anomaly") is True:

        results.append({
            "policy_id": "PAY-003",
            "status": "REVIEW_REQUIRED",
            "evidence": "Anomaly detected",
            "explanation": (
                "The anomaly detection model identified "
                "an unusual financial pattern."
            ),
            "recommended_action": (
                "Request additional finance review."
            )
        })

    return results