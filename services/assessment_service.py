from sqlalchemy import select

from database.models import IntelligenceAssessment

from services.risk_scoring import calculate_risk_score

from services.exposure_service import (
    calculate_invoice_exposure
)


ASSESSMENT_VERSION = "1.0"


def build_assessment(intelligence):

    risk = calculate_risk_score(intelligence)

    exposure = calculate_invoice_exposure(
        intelligence
    )

    return {
        **intelligence,
        "risk_assessment": risk,
        "financial_exposure": exposure,
        "assessment_version": ASSESSMENT_VERSION
    }


def save_assessment(
    session,
    occurrence_id,
    intelligence
):

    existing = session.scalar(
        select(IntelligenceAssessment).where(
            IntelligenceAssessment.occurrence_id
            == occurrence_id,
            IntelligenceAssessment.assessment_version
            == ASSESSMENT_VERSION
        )
    )

    if existing:
        return existing

    report = build_assessment(intelligence)

    risk = report["risk_assessment"]

    assessment = IntelligenceAssessment(
        occurrence_id=occurrence_id,
        assessment_version=ASSESSMENT_VERSION,
        risk_score=risk["score"],
        risk_level=risk["risk_level"],
        status=(
            "REVIEW_REQUIRED"
            if risk["requires_review"]
            else "NO_NEW_CONCERNS_IDENTIFIED"
        ),
        review_status=(
            "PENDING"
            if risk["requires_review"]
            else "NOT_REQUIRED"
        ),
        report=report
    )

    session.add(assessment)
    session.flush()

    return assessment


def serialize_assessment(assessment):

    return {
        "assessment_id": assessment.id,
        "occurrence_id": assessment.occurrence_id,
        "risk_score": assessment.risk_score,
        "risk_level": assessment.risk_level,
        "status": assessment.status,
        "review_status": assessment.review_status,
        "created_at": assessment.created_at.isoformat(),
        "report": assessment.report,
        "assessment_version": assessment.assessment_version,
    }