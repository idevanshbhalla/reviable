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

class Blocker(BaseModel):
    """A reason the customer is stuck."""

    code : str
    clears_when : Requirement | None = None
    cleared_by : str | None = None

class BlockerCheck(BaseModel):
    """The result of checking one blocker."""

    blocker : Blocker
    outcome : Outcome

class Decision(BaseModel):
    """The Final answer, with every check behind it."""

    outcome : Outcome
    checks : list[CheckResult]
    blocker_checks : list[BlockerCheck] = []

Status = Literal["blocked", "needs_info", "already_eligible", "newly_eligible"]