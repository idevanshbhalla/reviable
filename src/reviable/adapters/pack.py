from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel


class Attribute(BaseModel):
    """One thing this industry cares about, such as a fee."""

    label: str
    type: Literal["number", "text"]
    operator: Literal["eq", "gte", "lte"]
    values: list[str] = []
    about: Literal["offer", "customer"] = "offer"
    hint: str = ""


class Example(BaseModel):
    """A note with the right answers, to show the AI what to do."""

    note: str
    answers: dict[str, dict[str, str | int]]


class Pack(BaseModel):
    """The settings for one industry."""

    name: str
    attributes: dict[str, Attribute]
    blockers: dict[str, str] = {}
    examples: list[Example] = []

    def labels(self) -> dict[str, str]:
        """Give the readable name of every attribute."""
        return {key: attribute.label for key, attribute in self.attributes.items()}

    def clean(self, attribute: str, text: str) -> str | int | float:
        """Turn text into a clean value."""
        if self.attributes[attribute].type == "text":
            word = text.strip().lower()
            allowed = self.attributes[attribute].values
            if allowed and word not in allowed:
                raise ValueError(f"{attribute} should be {' or '.join(allowed)}, but got: {text}")
            return word

        try:
            number = float(text.replace(",", ""))
        except ValueError:
            raise ValueError(f"{attribute} should be a number, but got: {text}") from None

        return int(number) if number.is_integer() else number


def load_pack(path: str) -> Pack:
    """Read an industry pack from a YAML file."""
    return Pack.model_validate(yaml.safe_load(Path(path).read_text(encoding="utf-8")))