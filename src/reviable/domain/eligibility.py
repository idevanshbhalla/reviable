from reviable.domain.models import CheckResult, Decision, Requirement


def check_value(actual, operator, wanted):
    """Compare one fact about an offer with one customer requirement."""
    if actual is None:
        return "unknown"

    if operator == "eq":
        matches = actual == wanted
    elif operator == "gte":
        matches = actual >= wanted
    elif operator == "lte":
        matches = actual <= wanted
    else:
        raise ValueError(f"Unknown operator: {operator}")

    return "pass" if matches else "fail"


def check_requirement(requirement: Requirement, offer: dict) -> CheckResult:
    """Find the matching fact in the offer, then compare it."""
    actual = offer.get(requirement.attribute)
    outcome = check_value(actual, requirement.operator, requirement.value)
    return CheckResult(requirement=requirement, actual=actual, outcome=outcome)


def check_requirements(requirements: list[Requirement], offer: dict) -> Decision:
    """Check every requirement, then give one final answer with its checks."""
    checks = [check_requirement(requirement, offer) for requirement in requirements]
    outcomes = [check.outcome for check in checks]

    if not outcomes:
        final = "unknown"
    elif "fail" in outcomes:
        final = "fail"
    elif "unknown" in outcomes:
        final = "unknown"
    else:
        final = "pass"

    return Decision(outcome=final, checks=checks)
