from pydantic import BaseModel, ConfigDict


class AuditNarrative(BaseModel):

    model_config = ConfigDict(extra="forbid")

    executive_summary: str

    key_concerns: list[str]

    recommended_actions: list[str]