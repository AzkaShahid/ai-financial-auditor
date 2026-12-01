from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class ReviewRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    reviewer: str = Field(
        min_length=2,
        max_length=100
    )

    decision: Literal[
        "RESOLVED",
        "ESCALATED",
        "REJECTED"
    ]

    comments: str = Field(
        min_length=10,
        max_length=2000
    )