RISK_WEIGHTS = {
    "ALREADY_PAID_INVOICE": 100,
    "DUPLICATE_INVOICE": 70,
    "DUPLICATE_VALUE_CONFLICT": 80,
    "POSSIBLE_DUPLICATE": 35,
    "UNKNOWN_VENDOR": 60,
    "INACTIVE_VENDOR": 60,
    "POSSIBLE_VENDOR_MATCH": 25,
    "TOTAL_MISMATCH": 40,
    "SUBTOTAL_MISMATCH": 25,
    "LINE_ITEM_MISMATCH": 25,
    "TAX_MISMATCH": 15,
    "RECEIVED_QUANTITY_EXCEEDED": 35,
    "ORDER_QUANTITY_EXCEEDED": 35,
    "PO_PRICE_MISMATCH": 30,
    "MISSING_PURCHASE_ORDER": 30,
    "ANOMALY_DETECTED": 25,
    "MANAGEMENT_APPROVAL_REQUIRED": 20,
    "EXTRACTION_UNVERIFIED": 60,
    "ANOMALY_NOT_EVALUATED": 15,
    "POLICY_ASSESSMENT_UNVERIFIED": 25
}


def classify_score(score):

    if score >= 80:
        return "Critical"

    if score >= 50:
        return "High"

    if score >= 25:
        return "Medium"

    return "Low"


def calculate_risk_score(intelligence):

    factors = {}

    def add_factor(code, points, description):

        if code not in factors:
            factors[code] = {
                "factor": code,
                "points": points,
                "description": description
            }

    for finding in intelligence.get(
        "financial_findings", []
    ):

        code = finding["type"]

        default_points = {
            "High": 30,
            "Medium": 15,
            "Low": 5
        }.get(finding.get("severity"), 5)

        add_factor(
            code,
            RISK_WEIGHTS.get(code, default_points),
            finding.get("description", code)
        )

    anomaly = intelligence.get(
        "anomaly_detection", {}
    )

    if anomaly.get("is_anomaly") is True:

        add_factor(
            "ANOMALY_DETECTED",
            25,
            "Unusual financial pattern detected."
        )

    elif anomaly.get("status") == "NOT_EVALUATED":

        add_factor(
            "ANOMALY_NOT_EVALUATED",
            15,
            "Anomaly assessment was unavailable."
        )

    policy = intelligence.get(
        "policy_assessment", {}
    )

    for finding in policy.get("findings", []):

        if finding["policy_id"] == "PROC-004":

            add_factor(
                "MANAGEMENT_APPROVAL_REQUIRED",
                20,
                finding["explanation"]
            )

    if policy.get("status") in {
        "ASSESSMENT_FAILED",
        "VERIFICATION_REQUIRED",
        "INSUFFICIENT_CONTEXT"
    }:

        add_factor(
            "POLICY_ASSESSMENT_UNVERIFIED",
            25,
            "Policy assessment requires verification."
        )

    if intelligence.get("status") == (
        "INTELLIGENCE_SKIPPED"
    ):

        add_factor(
            "EXTRACTION_UNVERIFIED",
            60,
            "Document extraction requires verification."
        )

    raw_score = sum(
        factor["points"]
        for factor in factors.values()
    )

    score = min(raw_score, 100)

    # Preserve existing high-severity decisions.
    if intelligence.get("existing_risk_level") == "High":
        score = max(score, 50)

    elif intelligence.get("existing_risk_level") == "Medium":
        score = max(score, 25)

    risk_level = classify_score(score)

    requires_review = (
        score >= 25
        or intelligence.get("status")
        != "NO_NEW_CONCERNS_IDENTIFIED"
    )

    return {
        "score": score,
        "raw_score": raw_score,
        "risk_level": risk_level,
        "risk_factors": list(factors.values()),
        "requires_review": requires_review,
        "recommended_action": (
            "HOLD_FOR_HUMAN_REVIEW"
            if requires_review
            else "STANDARD_APPROVAL_WORKFLOW"
        ),
        "scoring_version": "1.0"
    }