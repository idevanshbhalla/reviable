from typing import Literal
from pydantic import BaseModel


class Requirement(BaseModel):
    """One thing the customer needs."""

    attribute: str
    operator: Literal["eq", "gte", "lte"]
    value: str | int | float
