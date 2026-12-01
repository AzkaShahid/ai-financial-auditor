import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from services.anomaly_service import detect_anomaly
from services.policy_retriever import retrieve_policies
from services.policy_service import evaluate_policy_compliance


normal_invoice = {
    "invoice_id": "ML-TEST-001",
    "vendor": "Digital Systems Ltd",
    "currency": "USD",
    "subtotal": "1800",
    "tax_rate": "10",
    "total": "1980",
    "items": [
        {"description": "Software License"},
        {"description": "Support"}
    ]
}

unusual_invoice = {
    **normal_invoice,
    "invoice_id": "ML-TEST-002",
    "subtotal": "45000",
    "total": "49500"
}


# Test 1 — Real anomaly detection

print("\n=== ANOMALY DETECTION ===")

for invoice in [normal_invoice, unusual_invoice]:

    result = detect_anomaly(invoice)

    print("\nInvoice:", invoice["invoice_id"])
    print("Total:", invoice["total"])
    print("Status:", result["status"])
    print("Score:", result["decision_score"])
    print("Ratio:", result.get("vendor_amount_ratio"))
    print("Signals:", result["signals"])


# Test 2 — Real semantic retrieval

print("\n=== SEMANTIC RETRIEVAL ===")

queries = [
    (
        "The supplier charged us for products "
        "that were never delivered.",
        "PROC-002"
    ),
    (
        "The same bill has already been paid "
        "and was submitted again.",
        "PAY-001"
    )
]

for query, expected_policy in queries:

    print("\nQuery:", query)

    results = retrieve_policies(query)

    retrieved_ids = []

    for policy in results:

        retrieved_ids.append(policy["policy_id"])

        print(
            policy["policy_id"],
            policy["similarity"]
        )

    print(
        "Expected policy retrieved:",
        expected_policy in retrieved_ids
    )


# Test 3 — High-value policy assessment

print("\n=== HIGH-VALUE POLICY ASSESSMENT ===")

anomaly = detect_anomaly(unusual_invoice)

assessment = evaluate_policy_compliance(
    unusual_invoice,
    [],
    anomaly
)

print("Status:", assessment["status"])

for finding in assessment["findings"]:

    print("\nPolicy:", finding["policy_id"])
    print("Status:", finding["status"])
    print("Explanation:", finding["explanation"])
    print("Action:", finding["recommended_action"])