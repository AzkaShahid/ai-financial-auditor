from pydantic import ValidationError

from schemas.policy_schema import (
    PolicyAssessment
)

from prompts.policy_prompt import (
    POLICY_SYSTEM_PROMPT,
    build_policy_prompt
)

from services.llm_service import (
    generate_structured_response
)

from services.policy_retriever import (
    retrieve_audit_policies
)
from services.policy_rules import (
    evaluate_policy_rules
)

from services.policy_retriever import (
    load_policy_chunks
)

def verify_policy_assessment(
    assessment,
    policies,
    facts_json
):

    policy_map = {
        policy["policy_id"]: policy
        for policy in policies
    }

    verified = []

    warnings = []

    for finding in assessment.findings:

        if finding.policy_id not in policy_map:

            warnings.append(
                f"Unknown policy citation: "
                f"{finding.policy_id}"
            )

            continue

        evidence = finding.evidence.strip()

        if (
            not evidence
            or evidence not in facts_json
        ):

            warnings.append(
                f"Unsupported evidence for "
                f"{finding.policy_id}"
            )

            continue

        policy = policy_map[finding.policy_id]

        verified.append({
            **finding.model_dump(),
            "policy_text": policy["text"],
            "policy_source": policy["source"]
        })

    return verified, warnings


def evaluate_policy_with_llm(
    invoice,
    findings,
    anomaly_result
):

    policies = retrieve_audit_policies(
        invoice,
        findings,
        anomaly_result
    )

    if not policies:

        return {
            "status": "INSUFFICIENT_CONTEXT",
            "findings": [],
            "warnings": [
                "No relevant policies retrieved."
            ],
            "retrieved_policies": []
        }

    prompt, facts_json = build_policy_prompt(
        invoice,
        findings,
        anomaly_result,
        policies
    )

    try:

        response = generate_structured_response(
            POLICY_SYSTEM_PROMPT,
            prompt,
            PolicyAssessment
        )

        assessment = (
            PolicyAssessment.model_validate_json(
                response
            )
        )

    except ValidationError:

        return {
            "status": "ASSESSMENT_FAILED",
            "findings": [],
            "warnings": [
                "Invalid LLM policy response."
            ],
            "retrieved_policies": policies
        }

    except Exception as error:

        return {
            "status": "ASSESSMENT_FAILED",
            "findings": [],
            "warnings": [str(error)],
            "retrieved_policies": policies
        }

    verified, warnings = verify_policy_assessment(
        assessment,
        policies,
        facts_json
    )

    if warnings:

        status = "VERIFICATION_REQUIRED"

    elif verified:

        status = "POLICY_REVIEW_REQUIRED"

    else:

        status = "NO_CONCERNS_IDENTIFIED"

    return {
        "status": status,
        "findings": verified,
        "warnings": warnings,
        "retrieved_policies": policies
    }
def evaluate_policy_compliance(
    invoice,
    findings,
    anomaly_result
):

    rule_findings = evaluate_policy_rules(
        invoice,
        findings,
        anomaly_result
    )

    retrieved_policies = retrieve_audit_policies(
        invoice,
        findings,
        anomaly_result
    )

    policy_map = {
        policy["policy_id"]: policy
        for policy in load_policy_chunks()
    }

    verified = []
    warnings = []

    for finding in rule_findings:

        policy = policy_map.get(
            finding["policy_id"]
        )

        if policy is None:

            warnings.append(
                f"Missing policy: "
                f"{finding['policy_id']}"
            )

            continue

        verified.append({
            **finding,
            "policy_text": policy["text"],
            "policy_source": policy["source"],
            "decision_source": "DETERMINISTIC_RULE"
        })

    if warnings:
        status = "VERIFICATION_REQUIRED"

    elif verified:
        status = "POLICY_REVIEW_REQUIRED"

    elif not retrieved_policies:
        status = "INSUFFICIENT_CONTEXT"

    else:
        status = "NO_CONCERNS_IDENTIFIED"

    return {
        "status": status,
        "findings": verified,
        "warnings": warnings,
        "retrieved_policies": retrieved_policies,
        "assessment_method": "HYBRID_RULE_RETRIEVAL"
    }