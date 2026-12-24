from typing import Literal

from pydantic import BaseModel

from reviable.domain.models import Blocker, Case, Requirement


class Finding(BaseModel):
    """One thing the AI found in a note, with the words that prove it."""

    kind: Literal["need", "fact", "blocker"]
    name: str
    quote: str
    value: str


def apply_findings(case: Case, findings: list[Finding], pack) -> Case:
    """Add findings to a customer. Raise ValueError if one makes no sense."""
    needs = {need.attribute: need for need in case.needs}
    facts = dict(case.facts)
    blockers = {blocker.code: blocker for blocker in case.blockers}

    for finding in findings:
        known = pack.blockers if finding.kind == "blocker" else pack.attributes
        if finding.name not in known:
            raise ValueError(f"Unknown {finding.kind}: {finding.name}")

        if finding.kind == "blocker":
            blockers.setdefault(finding.name, Blocker(code=finding.name))
        elif finding.kind == "fact":
            facts[finding.name] = pack.clean(finding.name, finding.value)
        else:
            needs[finding.name] = Requirement(
                attribute=finding.name,
                operator=pack.attributes[finding.name].operator,
                value=pack.clean(finding.name, finding.value),
            )

    return case.model_copy(
        update={
            "needs": list(needs.values()),
            "facts": facts,
            "blockers": list(blockers.values()),
        }
    )


def simple(text: str) -> str:
    """Ignore capital letters and extra spaces."""
    return " ".join(text.lower().split())


def is_usable(finding: Finding, note: str, pack) -> bool:
    """Check that the quote is really in the note and the value makes sense."""
    quote = simple(finding.quote)
    if not quote or quote not in simple(note):
        return False

    try:
        apply_findings(Case(), [finding], pack)
    except ValueError:
        return False
    return True


def sort_findings(
    findings: list[Finding], note: str, pack
) -> tuple[list[Finding], list[str]]:
    """Split the AI's answer into usable findings and unclear ones."""
    usable = [finding for finding in findings if is_usable(finding, note, pack)]
    unclear = [finding.quote for finding in findings if finding not in usable]
    return usable, unclear