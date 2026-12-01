import json

import numpy as np
import pandas as pd
import pytest

from sklearn.ensemble import IsolationForest
from services.policy_rules import (
    evaluate_policy_rules
)
from services.feature_engineering import (
    FEATURE_COLUMNS,
    build_vendor_profiles,
    build_invoice_features,
    build_feature_dataframe
)

from services.anomaly_service import (
    detect_anomaly
)

from services.policy_retriever import (
    chunk_policy_document,
    rank_policy_chunks,
    build_policy_queries
)

from schemas.policy_schema import (
    PolicyAssessment
)

from services.policy_service import (
    evaluate_policy_with_llm,
    verify_policy_assessment,
    evaluate_policy_compliance
)

from services.intelligence_service import (
    analyze_invoice_intelligence
)


@pytest.fixture
def sample_invoice():

    return {
        "invoice_id": "TEST-001",
        "vendor": "Test Vendor",
        "currency": "USD",
        "subtotal": "1800",
        "tax_rate": "10",
        "total": "1980",
        "items": [
            {"description": "Product A"},
            {"description": "Product B"}
        ]
    }


@pytest.fixture
def profiles():

    return {
        "Test Vendor": 2000.0
    }


@pytest.fixture
def sample_policies():

    return [{
        "policy_id": "PAY-001",
        "source": "payment_policy.txt",
        "text": (
            "Duplicate invoices require review."
        ),
        "similarity": 0.85
    }]


@pytest.fixture
def model_artifact(profiles):

    rng = np.random.default_rng(42)

    records = []

    for total in rng.normal(
        2000,
        150,
        200
    ):

        records.append({
            "vendor": "Test Vendor",
            "currency": "USD",
            "total": float(total),
            "subtotal": float(total / 1.10),
            "tax_rate": 10,
            "item_count": 2
        })

    features = build_feature_dataframe(
        records,
        profiles
    )

    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=42
    )

    model.fit(features)

    return {
        "model": model,
        "vendor_profiles": profiles,
        "feature_columns": FEATURE_COLUMNS,
        "model_version": "test"
    }


def test_vendor_median():

    dataframe = pd.DataFrame({
        "vendor": ["A", "A", "A"],
        "total": [1000, 2000, 50000]
    })

    profiles = build_vendor_profiles(
        dataframe
    )

    assert profiles["A"] == 2000


def test_feature_engineering(
    sample_invoice,
    profiles
):

    features = build_invoice_features(
        sample_invoice,
        profiles
    )

    assert features[
        "vendor_amount_ratio"
    ] == pytest.approx(0.99)

    assert features["item_count"] == 2


def test_feature_column_order(
    sample_invoice,
    profiles
):

    dataframe = build_feature_dataframe(
        [sample_invoice],
        profiles
    )

    assert list(
        dataframe.columns
    ) == FEATURE_COLUMNS


def test_unknown_vendor(
    sample_invoice,
    profiles
):

    sample_invoice["vendor"] = "Unknown"

    with pytest.raises(ValueError):

        build_invoice_features(
            sample_invoice,
            profiles
        )


def test_unsupported_currency(
    sample_invoice,
    profiles
):

    sample_invoice["currency"] = "PKR"

    with pytest.raises(ValueError):

        build_invoice_features(
            sample_invoice,
            profiles
        )


def test_invalid_total(
    sample_invoice,
    profiles
):

    sample_invoice["total"] = "-100"

    with pytest.raises(ValueError):

        build_invoice_features(
            sample_invoice,
            profiles
        )


def test_empty_items(
    sample_invoice,
    profiles
):

    sample_invoice["items"] = []

    with pytest.raises(ValueError):

        build_invoice_features(
            sample_invoice,
            profiles
        )


def test_normal_invoice(
    sample_invoice,
    model_artifact
):

    result = detect_anomaly(
        sample_invoice,
        model_artifact
    )

    assert result["is_anomaly"] is False


def test_extreme_invoice(
    sample_invoice,
    model_artifact
):

    sample_invoice["total"] = "50000"

    sample_invoice["subtotal"] = "45000"

    result = detect_anomaly(
        sample_invoice,
        model_artifact
    )

    assert result["is_anomaly"] is True

    assert result["signals"]


def test_anomaly_unavailable(
    sample_invoice,
    model_artifact
):

    sample_invoice["vendor"] = "Unknown"

    result = detect_anomaly(
        sample_invoice,
        model_artifact
    )

    assert result["status"] == "NOT_EVALUATED"

    assert result["is_anomaly"] is None


def test_policy_chunking():

    text = """
[PAY-001]
Duplicate invoices require review.

[PAY-002]
Incorrect totals require correction.
"""

    chunks = chunk_policy_document(
        text,
        "payment_policy.txt"
    )

    assert len(chunks) == 2

    assert chunks[0]["policy_id"] == "PAY-001"

    assert chunks[1]["policy_id"] == "PAY-002"


def test_semantic_ranking():

    chunks = [
        {"policy_id": "PAY-001"},
        {"policy_id": "PAY-002"}
    ]

    embeddings = np.array([
        [1.0, 0.0],
        [0.0, 1.0]
    ])

    query = np.array([1.0, 0.0])

    results = rank_policy_chunks(
        chunks,
        embeddings,
        query,
        top_k=1
    )

    assert results[0][
        "policy_id"
    ] == "PAY-001"


def test_similarity_threshold():

    chunks = [
        {"policy_id": "PAY-001"}
    ]

    embeddings = np.array([
        [1.0, 0.0]
    ])

    query = np.array([0.0, 1.0])

    results = rank_policy_chunks(
        chunks,
        embeddings,
        query,
        min_similarity=0.25
    )

    assert results == []


def test_multiple_retrieval_queries(
    sample_invoice
):

    findings = [{
        "type": "DUPLICATE_INVOICE",
        "description": "Invoice already exists."
    }]

    queries = build_policy_queries(
        sample_invoice,
        findings,
        {"is_anomaly": True}
    )

    assert len(queries) == 3


def test_valid_policy_citation(
    sample_policies
):

    assessment = PolicyAssessment(
        findings=[{
            "policy_id": "PAY-001",
            "status": "REVIEW_REQUIRED",
            "explanation": "Duplicate invoice.",
            "evidence": "DUPLICATE_INVOICE",
            "recommended_action": (
                "Review invoice history."
            )
        }],
        summary="Review required."
    )

    verified, warnings = (
        verify_policy_assessment(
            assessment,
            sample_policies,
            '{"type": "DUPLICATE_INVOICE"}'
        )
    )

    assert len(verified) == 1

    assert warnings == []


def test_invalid_policy_citation(
    sample_policies
):

    assessment = PolicyAssessment(
        findings=[{
            "policy_id": "FAKE-999",
            "status": "REVIEW_REQUIRED",
            "explanation": "Unknown policy.",
            "evidence": "DUPLICATE_INVOICE",
            "recommended_action": "Review."
        }],
        summary="Review."
    )

    verified, warnings = (
        verify_policy_assessment(
            assessment,
            sample_policies,
            "DUPLICATE_INVOICE"
        )
    )

    assert verified == []

    assert len(warnings) == 1


def test_unsupported_policy_evidence(
    sample_policies
):

    assessment = PolicyAssessment(
        findings=[{
            "policy_id": "PAY-001",
            "status": "REVIEW_REQUIRED",
            "explanation": "Already paid.",
            "evidence": "PAID_IN_FULL",
            "recommended_action": "Review."
        }],
        summary="Review."
    )

    verified, warnings = (
        verify_policy_assessment(
            assessment,
            sample_policies,
            "DUPLICATE_INVOICE"
        )
    )

    assert verified == []

    assert warnings


def test_policy_evaluation(
    monkeypatch,
    sample_invoice,
    sample_policies
):

    monkeypatch.setattr(
        "services.policy_service."
        "retrieve_audit_policies",
        lambda *args: sample_policies
    )

    response = {
        "findings": [{
            "policy_id": "PAY-001",
            "status": "REVIEW_REQUIRED",
            "explanation": "Duplicate invoice.",
            "evidence": "DUPLICATE_INVOICE",
            "recommended_action": (
                "Review invoice history."
            )
        }],
        "summary": "Review required."
    }

    monkeypatch.setattr(
        "services.policy_service."
        "generate_structured_response",
        lambda *args: json.dumps(response)
    )

    result = evaluate_policy_with_llm(
        sample_invoice,
        [{
            "type": "DUPLICATE_INVOICE",
            "description": "Already exists."
        }],
        {"is_anomaly": False}
    )

    assert result["status"] == (
        "POLICY_REVIEW_REQUIRED"
    )

    assert len(result["findings"]) == 1


def test_no_policy_context(
    monkeypatch,
    sample_invoice
):

    monkeypatch.setattr(
        "services.policy_service."
        "retrieve_audit_policies",
        lambda *args: []
    )

    result = evaluate_policy_with_llm(
        sample_invoice,
        [],
        {"is_anomaly": False}
    )

    assert result["status"] == (
        "INSUFFICIENT_CONTEXT"
    )


def test_intelligence_preserves_review(
    monkeypatch,
    sample_invoice
):

    monkeypatch.setattr(
        "services.intelligence_service."
        "detect_anomaly",
        lambda *args: {
            "status": "NORMAL",
            "is_anomaly": False
        }
    )

    monkeypatch.setattr(
    "services.intelligence_service."
    "evaluate_policy_compliance",
    lambda *args: {
        "status": "NO_CONCERNS_IDENTIFIED",
        "findings": []
    }
)

    result = analyze_invoice_intelligence({
        "invoice_data": sample_invoice,
        "status": "REVIEW_REQUIRED",
        "risk_level": "High",
        "findings": [{
            "type": "TOTAL_MISMATCH"
        }]
    })

    assert result["status"] == (
        "REVIEW_REQUIRED"
    )
    



def test_low_value_no_approval(sample_invoice):

    sample_invoice["total"] = "2000"

    results = evaluate_policy_rules(
        sample_invoice,
        [],
        {"is_anomaly": False}
    )

    assert results == []


def test_high_value_requires_approval(
    sample_invoice
):

    sample_invoice["total"] = "49500"

    results = evaluate_policy_rules(
        sample_invoice,
        [],
        {"is_anomaly": False}
    )

    assert any(
        result["policy_id"] == "PROC-004"
        for result in results
    )


def test_approval_threshold_boundary(
    sample_invoice
):

    sample_invoice["total"] = "10000"

    results = evaluate_policy_rules(
        sample_invoice,
        [],
        {"is_anomaly": False}
    )

    assert results == []


def test_duplicate_policy_rule(sample_invoice):

    findings = [{
        "type": "DUPLICATE_INVOICE",
        "description": "Invoice already exists."
    }]

    results = evaluate_policy_rules(
        sample_invoice,
        findings,
        {"is_anomaly": False}
    )

    assert results[0]["policy_id"] == "PAY-001"


def test_total_mismatch_policy(sample_invoice):

    findings = [{
        "type": "TOTAL_MISMATCH",
        "description": "Invoice total is incorrect."
    }]

    results = evaluate_policy_rules(
        sample_invoice,
        findings,
        {"is_anomaly": False}
    )

    assert results[0]["policy_id"] == "PAY-002"


def test_anomaly_policy_rule(sample_invoice):

    results = evaluate_policy_rules(
        sample_invoice,
        [],
        {"is_anomaly": True}
    )

    assert results[0]["policy_id"] == "PAY-003"
    
from services.policy_retriever import (
    build_policy_search_text
)


def test_policy_search_enrichment():

    chunk = {
        "policy_id": "PROC-002",
        "text": "Invoice quantity must not exceed received quantity."
    }

    search_text = build_policy_search_text(
        chunk
    )

    assert chunk["text"] in search_text

    assert "Undelivered goods" in search_text


def test_policy_enrichment_preserves_original():

    chunk = {
        "policy_id": "PROC-002",
        "text": "Original company policy."
    }

    original_text = chunk["text"]

    build_policy_search_text(chunk)

    assert chunk["text"] == original_text