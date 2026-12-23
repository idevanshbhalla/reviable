from reviable.domain.models import Requirement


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


def check_requirement(requirement: Requirement, offer: dict):
    """Fine the matching fact of the offer, then compare it."""
    actual = offer.get(requirement.attribute)
    return check_value(actual, requirement.operator, requirement.value)
