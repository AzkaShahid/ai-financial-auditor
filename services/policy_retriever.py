import re

from functools import lru_cache

import numpy as np

from config import (
    POLICIES_DIR,
    RAG_TOP_K,
    RAG_MIN_SIMILARITY
)

from services.embedding_service import (
    generate_embeddings
)

POLICY_SEARCH_CONTEXT = {
    "PROC-001": (
        "Purchase order verification, PO matching, "
        "supplier identity, vendor and currency."
    ),

    "PROC-002": (
        "Undelivered goods, products never delivered, "
        "missing shipment, supplier charged for "
        "unreceived products, partial delivery, "
        "goods receipt mismatch, excess billed quantity."
    ),

    "PROC-003": (
        "Incorrect unit price, supplier overcharging, "
        "price discrepancy, unauthorized price increase."
    ),

    "PROC-004": (
        "High-value invoice, spending limit, "
        "management approval, payment authorization."
    ),

    "PROC-005": (
        "Missing purchase order, missing PO number, "
        "procurement verification."
    ),

    "PAY-001": (
        "Duplicate invoice, repeated bill, double billing, "
        "duplicate payment, previously paid invoice."
    ),

    "PAY-002": (
        "Incorrect invoice total, calculation error, "
        "arithmetic discrepancy, incorrect tax, "
        "subtotal mismatch."
    ),

    "PAY-003": (
        "Unusual invoice amount, abnormal spending, "
        "financial anomaly, suspicious purchasing pattern."
    ),

    "PAY-004": (
        "Missing invoice information, OCR error, "
        "unverified extraction, incomplete document."
    ),

    "PAY-005": (
        "Audit history, financial traceability, "
        "audit records, payment authorization."
    ),

    "VEND-001": (
        "Approved supplier, registered vendor, "
        "active vendor verification."
    ),

    "VEND-002": (
        "Similar vendor names, spelling differences, "
        "fuzzy matching, supplier identity confirmation."
    ),

    "VEND-003": (
        "Unknown supplier, inactive vendor, "
        "unregistered supplier."
    ),

    "VEND-004": (
        "Bank account changes, new bank details, "
        "supplier banking verification."
    )
}

def chunk_policy_document(
    text,
    source
):

    pattern = (
        r"\[([A-Z]+-\d+)\]\s*"
        r"(.*?)(?=\n\s*\[[A-Z]+-\d+\]|\Z)"
    )

    matches = re.findall(
        pattern,
        text,
        flags=re.DOTALL
    )

    return [
        {
            "policy_id": policy_id,
            "source": source,
            "text": content.strip()
        }
        for policy_id, content in matches
        if content.strip()
    ]


def load_policy_chunks():

    chunks = []

    for file_path in sorted(
        POLICIES_DIR.glob("*.txt")
    ):

        text = file_path.read_text(
            encoding="utf-8"
        )

        chunks.extend(
            chunk_policy_document(
                text,
                file_path.name
            )
        )

    if not chunks:

        raise ValueError(
            "No policy sections found."
        )

    policy_ids = [
        chunk["policy_id"]
        for chunk in chunks
    ]

    if len(policy_ids) != len(set(policy_ids)):

        raise ValueError(
            "Duplicate policy IDs detected."
        )

    return chunks

def build_policy_search_text(chunk):

    context = POLICY_SEARCH_CONTEXT.get(
        chunk["policy_id"],
        ""
    )

    return (
        f"{chunk['text']}\n"
        f"Related terminology: {context}"
    ).strip()

@lru_cache(maxsize=1)
def build_policy_index():

    chunks = load_policy_chunks()

    search_texts = [
        build_policy_search_text(chunk)
        for chunk in chunks
    ]

    embeddings = generate_embeddings(
        search_texts
    )

    return chunks, embeddings


def rank_policy_chunks(
    chunks,
    embeddings,
    query_embedding,
    top_k=RAG_TOP_K,
    min_similarity=RAG_MIN_SIMILARITY
):

    # Embeddings are already L2-normalized.
    # Dot product equals cosine similarity.

    scores = embeddings @ query_embedding

    ranked_indices = np.argsort(
        scores
    )[::-1]

    results = []

    for index in ranked_indices[:top_k]:

        score = float(scores[index])

        if score < min_similarity:

            continue

        results.append({
            **chunks[index],
            "similarity": round(score, 4)
        })

    return results


def retrieve_policies(
    query,
    top_k=RAG_TOP_K
):

    chunks, embeddings = build_policy_index()

    query_embedding = generate_embeddings(
        [query]
    )[0]

    return rank_policy_chunks(
        chunks,
        embeddings,
        query_embedding,
        top_k=top_k
    )


def build_policy_queries(
    invoice,
    findings,
    anomaly_result
):

    queries = [
        (
            "Invoice payment approval requirements "
            f"for a total of {invoice['total']} "
            f"{invoice['currency']}."
        )
    ]

    for finding in findings:

        queries.append(
            f"{finding['type'].replace('_', ' ')}. "
            f"{finding['description']}"
        )

    if anomaly_result.get("is_anomaly"):

        queries.append(
            "Unusual financial patterns and "
            "anomaly detection review requirements."
        )

    return queries


def retrieve_audit_policies(
    invoice,
    findings,
    anomaly_result
):

    queries = build_policy_queries(
        invoice,
        findings,
        anomaly_result
    )

    retrieved = {}

    for query in queries:

        for policy in retrieve_policies(query):

            policy_id = policy["policy_id"]

            previous = retrieved.get(policy_id)

            if (
                previous is None
                or policy["similarity"]
                > previous["similarity"]
            ):

                retrieved[policy_id] = policy

    return sorted(
        retrieved.values(),
        key=lambda policy: policy["similarity"],
        reverse=True
    )