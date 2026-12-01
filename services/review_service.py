from sqlalchemy import select

from database.models import (
    IntelligenceAssessment,
    ReviewDecision
)


def submit_review(session, assessment_id, request):

    assessment = session.scalar(
        select(IntelligenceAssessment)
        .where(
            IntelligenceAssessment.id == assessment_id
        )
        .with_for_update()
    )

    if assessment is None:
        raise LookupError("Assessment not found.")

    if assessment.review_status not in {
        "PENDING", "ESCALATED"
    }:
        raise ValueError(
            "This assessment is not open for review."
        )

    if (
        assessment.review_status == "ESCALATED"
        and request.decision == "ESCALATED"
    ):
        raise ValueError(
            "Assessment is already escalated."
        )

    review = ReviewDecision(
        assessment_id=assessment.id,
        reviewer=request.reviewer,
        decision=request.decision,
        previous_status=assessment.review_status,
        comments=request.comments
    )

    assessment.review_status = request.decision

    session.add(review)
    session.flush()

    return serialize_review(review)


def serialize_review(review):

    return {
        "review_id": review.id,
        "assessment_id": review.assessment_id,
        "reviewer": review.reviewer,
        "decision": review.decision,
        "previous_status": review.previous_status,
        "comments": review.comments,
        "created_at": review.created_at.isoformat()
    }


def get_review_history(session, assessment_id):

    reviews = session.scalars(
        select(ReviewDecision)
        .where(
            ReviewDecision.assessment_id
            == assessment_id
        )
        .order_by(ReviewDecision.id.desc())
    ).all()

    return [
        serialize_review(review)
        for review in reviews
    ]