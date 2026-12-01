import pytest

from sqlalchemy import create_engine, select

from sqlalchemy.orm import Session

from fastapi.testclient import TestClient

from database.connection import Base

from database.models import (
    InvoiceOccurrence,
    IntelligenceAssessment
)

from services.risk_scoring import (
    calculate_risk_score,
    classify_score
)

from services.exposure_service import (
    calculate_invoice_exposure,
    aggregate_exposure
)

from services.assessment_service import (
    build_assessment,
    save_assessment
)

from services.automation_service import (
    notify_high_risk
)

from services.narrative_service import (
    generate_audit_narrative
)

from api.app import app


@pytest.fixture
def intelligence():

    return {
        "invoice_id": "TEST-001",
        "vendor": "Test Vendor",
        "currency": "USD",
        "status": "NO_NEW_CONCERNS_IDENTIFIED",
        "existing_risk_level": "Low",
        "is_duplicate": False,
        "financial_findings": [],
        "anomaly_detection": {
            "status": "NORMAL",
            "is_anomaly": False
        },
        "policy_assessment": {
            "status": "NO_CONCERNS_IDENTIFIED",
            "findings": []
        }
    }


@pytest.fixture
def mismatch():

    return {
        "type": "TOTAL_MISMATCH",
        "severity": "High",
        "description": "Incorrect invoice total.",
        "difference": "350.00"
    }


def test_zero_risk(intelligence):

    result = calculate_risk_score(intelligence)

    assert result["score"] == 0

    assert result["risk_level"] == "Low"

    assert result["requires_review"] is False


def test_duplicate_risk(intelligence):

    intelligence["financial_findings"] = [{
        "type": "DUPLICATE_INVOICE",
        "severity": "High",
        "description": "Duplicate invoice."
    }]

    result = calculate_risk_score(intelligence)

    assert result["score"] == 70

    assert result["risk_level"] == "High"


def test_risk_score_cap(
    intelligence,
    mismatch
):

    intelligence["financial_findings"] = [
        mismatch,
        {
            "type": "DUPLICATE_INVOICE",
            "severity": "High"
        }
    ]

    result = calculate_risk_score(intelligence)

    assert result["raw_score"] == 110

    assert result["score"] == 100

    assert result["risk_level"] == "Critical"


def test_repeated_factor_not_double_counted(
    intelligence,
    mismatch
):

    intelligence["financial_findings"] = [
        mismatch,
        mismatch
    ]

    result = calculate_risk_score(intelligence)

    assert result["score"] == 40


def test_anomaly_risk(intelligence):

    intelligence["anomaly_detection"] = {
        "status": "ANOMALY",
        "is_anomaly": True
    }

    result = calculate_risk_score(intelligence)

    assert result["score"] == 25

    assert result["requires_review"] is True


def test_high_value_policy_risk(intelligence):

    intelligence["policy_assessment"]["findings"] = [{
        "policy_id": "PROC-004",
        "explanation": "Management approval required."
    }]

    intelligence["status"] = "REVIEW_REQUIRED"

    result = calculate_risk_score(intelligence)

    assert result["score"] == 20

    assert result["requires_review"] is True


def test_existing_high_risk_preserved(
    intelligence
):

    intelligence["existing_risk_level"] = "High"

    result = calculate_risk_score(intelligence)

    assert result["score"] >= 50


def test_unverified_extraction(intelligence):

    intelligence["status"] = "INTELLIGENCE_SKIPPED"

    result = calculate_risk_score(intelligence)

    assert result["requires_review"] is True

    assert result["risk_level"] == "High"


def test_risk_boundaries():

    assert classify_score(24) == "Low"

    assert classify_score(25) == "Medium"

    assert classify_score(50) == "High"

    assert classify_score(80) == "Critical"


def test_overpayment(intelligence, mismatch):

    intelligence["financial_findings"] = [mismatch]

    result = calculate_invoice_exposure(
        intelligence
    )

    assert result["arithmetic_overpayment"] == "350.00"

    assert result["arithmetic_underpayment"] == "0.00"


def test_underpayment(intelligence, mismatch):

    mismatch["difference"] = "-200"

    intelligence["financial_findings"] = [mismatch]

    result = calculate_invoice_exposure(
        intelligence
    )

    assert result["arithmetic_underpayment"] == "200.00"


def test_dependent_exposure_not_counted(
    intelligence,
    mismatch
):

    intelligence["financial_findings"] = [
        mismatch,
        {
            "type": "TAX_MISMATCH",
            "difference": "50"
        }
    ]

    result = calculate_invoice_exposure(
        intelligence
    )

    assert result[
        "absolute_arithmetic_exposure"
    ] == "350.00"


def test_duplicate_exposure_excluded(
    intelligence,
    mismatch
):

    intelligence["financial_findings"] = [mismatch]

    original = build_assessment(intelligence)

    duplicate = build_assessment({
        **intelligence,
        "is_duplicate": True
    })

    totals = aggregate_exposure([
        original,
        duplicate
    ])

    assert totals["USD"]["overpayments"] == "350.00"


def test_currency_separation(
    intelligence,
    mismatch
):

    intelligence["financial_findings"] = [mismatch]

    usd = build_assessment(intelligence)

    eur = build_assessment({
        **intelligence,
        "currency": "EUR"
    })

    totals = aggregate_exposure([usd, eur])

    assert totals["USD"]["overpayments"] == "350.00"

    assert totals["EUR"]["overpayments"] == "350.00"


def test_assessment_persistence(intelligence):

    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    with Session(engine) as session:

        occurrence = InvoiceOccurrence(
            file_name="test.pdf",
            file_hash="a" * 64,
            source_index=1,
            source_pages=[1]
        )

        session.add(occurrence)
        session.flush()

        first = save_assessment(
            session,
            occurrence.id,
            intelligence
        )

        second = save_assessment(
            session,
            occurrence.id,
            intelligence
        )

        assert first.id == second.id

        records = session.scalars(
            select(IntelligenceAssessment)
        ).all()

        assert len(records) == 1

    engine.dispose()


def test_automation_low_risk():

    result = notify_high_risk({
        "risk_level": "Low"
    })

    assert result["status"] == "NOT_REQUIRED"


def test_automation_disabled(monkeypatch):

    monkeypatch.setenv(
        "N8N_ENABLED",
        "false"
    )

    result = notify_high_risk({
        "risk_level": "High"
    })

    assert result["status"] == "DISABLED"


def test_narrative_fallback(
    monkeypatch,
    intelligence
):

    def fail(*args, **kwargs):
        raise RuntimeError("LLM unavailable")

    monkeypatch.setattr(
        "services.narrative_service."
        "generate_structured_response",
        fail
    )

    report = build_assessment(intelligence)

    result = generate_audit_narrative(report)

    assert result["status"] == "FALLBACK"

    assert result["source"] == "DETERMINISTIC"


def test_api_root():

    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200

    assert response.json()["version"] == "1.0.0"


def test_api_rejects_non_pdf():

    client = TestClient(app)

    response = client.post(
        "/api/audit",
        files={
            "file": (
                "test.txt",
                b"Not a PDF",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400