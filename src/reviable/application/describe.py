from reviable.application.recoveries import Recovery
from reviable.domain.explain import explain_check


def reasons_before(
    recovery: Recovery, labels: dict[str, str], blockers: dict[str, str]
) -> list[str]:
    """Say in plain words why the customer was stuck."""
    if recovery.before is None:
        return ["This offer did not exist."]
    if recovery.before.decision is None:
        return ["The customer had asked not to be contacted."]

    decision = recovery.before.decision
    reasons = [explain_check(c, labels) for c in decision.checks if c.outcome != "pass"]

    for check in decision.blocker_checks:
        if check.outcome != "pass":
            code = check.blocker.code
            reasons.append(f"{blockers.get(code, code)}.")

    for check in recovery.before.rule_checks:
        if check.outcome != "pass":
            attribute = check.requirement.attribute
            label = labels.get(attribute, attribute)
            reasons.append(f"{label} did not yet meet the offer's rule.")

    return reasons


def reasons_now(recovery: Recovery, labels: dict[str, str]) -> list[str]:
    """Say in plain words why the customer fits now."""
    return [explain_check(check, labels) for check in recovery.after.decision.checks]