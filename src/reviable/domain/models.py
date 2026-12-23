from typing import Literal
from pydantic import BaseModel


class Requirement(BaseModel):
    """One thing the customer needs."""

    attribute: str
    operator: Literal["eq", "gte", "lte"]
    value: str | int | float

Outcome = Literal["pass", "fail", "unknown"]

class CheckResult(BaseModel):
    """The result of checking one requirement."""

    requirement: Requirement
    actual: str | int | float | None
    outcome: Outcome

class Decision(BaseModel):
    """The final answer, with every check behind it."""
    
    outcome: Outcome
    checks: list[CheckResult]

Status = Literal["blocked", "needs_info", "already_eligible", "newly_eligible"]
