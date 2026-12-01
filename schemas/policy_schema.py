from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict
)


class PolicyFinding(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    policy_id: str

    status: Literal[
        "POTENTIAL_VIOLATION",
        "APPROVAL_REQUIRED",
        "REVIEW_REQUIRED"
    ]

    explanation: str

    evidence: str

    recommended_action: str


class PolicyAssessment(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    findings: list[PolicyFinding]

    summary: str