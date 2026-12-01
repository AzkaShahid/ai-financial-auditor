import os

import httpx

from dotenv import load_dotenv


load_dotenv()


def notify_high_risk(assessment):

    if assessment["risk_level"] not in {
        "High", "Critical"
    }:

        return {
            "status": "NOT_REQUIRED"
        }

    if os.getenv(
        "N8N_ENABLED", "false"
    ).lower() != "true":

        return {
            "status": "DISABLED"
        }

    report = assessment["report"]

    payload = {
        "event_id": (
            f"audit-{assessment['assessment_id']}"
        ),
        "event": "HIGH_RISK_INVOICE",
        "assessment_id": assessment["assessment_id"],
        "invoice_id": report.get("invoice_id"),
        "vendor": report.get("vendor"),
        "risk_score": assessment["risk_score"],
        "risk_level": assessment["risk_level"],
        "recommended_action": report[
            "risk_assessment"
        ]["recommended_action"]
    }

    try:

        response = httpx.post(
            os.environ["N8N_WEBHOOK_URL"],
            json=payload,
            headers={
                "X-Audit-Secret": os.environ[
                    "N8N_WEBHOOK_SECRET"
                ]
            },
            timeout=10
        )

        response.raise_for_status()

        return {
            "status": "SENT",
            "event_id": payload["event_id"]
        }

    except Exception:

        return {
            "status": "DELIVERY_FAILED",
            "event_id": payload["event_id"]
        }