from reviable.domain.models import CheckResult


def format_value(value):
    """Write a value the wat a person reads it."""
    if isinstance(value, str):
        return value
    return f"{value:,}"

def explain_check(check: CheckResult, labels: dict[str, str]) -> str:
    """Turn one check into a sentense for a salesperson to read."""
    requirement = check.requirement
    label = labels.get(requirement.attribute, requirement.attribute)
    wanted = format_value(requirement.value)

    if requirement.operator == "gte":
        wanted = f"{wanted} or more"
    elif requirement.operator == "lte":
        wanted = f"{wanted} or less"

    if check.actual is None:
        return f"{label} is not recorded, customer wanted {wanted}."

    return f"{label} is {format_value(check.actual)}, customer wanted {wanted}."