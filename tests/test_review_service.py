import pytest

from pydantic import ValidationError

from sqlalchemy import create_engine

from sqlalchemy.orm import Session

from database.connection import Base

from database.models import (
    InvoiceOccurrence,
    IntelligenceAssessment
)

from schemas.review_schema import ReviewRequest

from services.review_service import (
    submit_review,
    get_review_history
)


@pytest.fixture
def db():

    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    with Session(engine) as session:

        occurrence = InvoiceOccurrence(
            file_name="test.pdf",
            file_hash="b" * 64,
            source_index=1,
            source_pages=[1]
        )

        session.add(occurrence)
        session.flush()

        assessment = IntelligenceAssessment(
            occurrence_id=occurrence.id,
            assessment_version="1.0",
            risk_score=100,
            risk_level="Critical",
            status="REVIEW_REQUIRED",
            review_status="PENDING",
            report={
                "financial_findings": [
                    {"type": "DUPLICATE_INVOICE"}
                ]
            }
        )

        session.add(assessment)
        session.flush()

        yield session, assessment

    engine.dispose()


def make_request(decision="RESOLVED"):

    return ReviewRequest(
        reviewer="Finance Analyst",
        decision=decision,
        comments="Reviewed the supporting invoice evidence."
    )


def test_resolve_review(db):

    session, assessment = db

    result = submit_review(
        session,
        assessment.id,
        make_request()
    )

    assert result["decision"] == "RESOLVED"

    assert assessment.review_status == "RESOLVED"


def test_escalate_review(db):

    session, assessment = db

    submit_review(
        session,
        assessment.id,
        make_request("ESCALATED")
    )

    assert assessment.review_status == "ESCALATED"


def test_reject_review(db):

    session, assessment = db

    submit_review(
        session,
        assessment.id,
        make_request("REJECTED")
    )

    assert assessment.review_status == "REJECTED"


def test_original_risk_preserved(db):

    session, assessment = db

    submit_review(
        session,
        assessment.id,
        make_request()
    )

    assert assessment.risk_score == 100

    assert assessment.risk_level == "Critical"

    assert assessment.status == "REVIEW_REQUIRED"

    assert assessment.report["financial_findings"] == [
        {"type": "DUPLICATE_INVOICE"}
    ]


def test_review_history(db):

    session, assessment = db

    submit_review(
        session,
        assessment.id,
        make_request("ESCALATED")
    )

    submit_review(
        session,
        assessment.id,
        make_request("RESOLVED")
    )

    history = get_review_history(
        session,
        assessment.id
    )

    assert len(history) == 2

    assert history[0]["decision"] == "RESOLVED"

    assert history[0]["previous_status"] == "ESCALATED"

    assert history[1]["previous_status"] == "PENDING"


def test_closed_review_cannot_be_modified(db):

    session, assessment = db

    submit_review(
        session,
        assessment.id,
        make_request()
    )

    with pytest.raises(ValueError):

        submit_review(
            session,
            assessment.id,
            make_request("REJECTED")
        )


def test_missing_assessment(db):

    session, _ = db

    with pytest.raises(LookupError):

        submit_review(
            session,
            99999,
            make_request()
        )


def test_review_not_required(db):

    session, assessment = db

    assessment.review_status = "NOT_REQUIRED"

    with pytest.raises(ValueError):

        submit_review(
            session,
            assessment.id,
            make_request()
        )


def test_invalid_decision():

    with pytest.raises(ValidationError):

        make_request("APPROVE_PAYMENT")


def test_short_comments():

    with pytest.raises(ValidationError):

        ReviewRequest(
            reviewer="Analyst",
            decision="RESOLVED",
            comments="OK"
        )


def test_blank_reviewer():

    with pytest.raises(ValidationError):

        ReviewRequest(
            reviewer="   ",
            decision="RESOLVED",
            comments="Invoice evidence was reviewed."
        )


def test_repeated_escalation(db):

    session, assessment = db

    submit_review(
        session,
        assessment.id,
        make_request("ESCALATED")
    )

    with pytest.raises(ValueError):

        submit_review(
            session,
            assessment.id,
            make_request("ESCALATED")
        )