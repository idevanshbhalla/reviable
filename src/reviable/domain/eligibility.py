from reviable.domain.models import (
    Blocker,
    BlockerCheck,
    Case,
    CheckResult,
    Decision,
    Evaluation,
    Offer,
    Outcome,
    Requirement,
    Status,
)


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


def combine_outcomes(outcomes: list[Outcome]) -> Outcome:
    """Turn many small answers into one final answer."""
    if not outcomes:
        return "unknown"
    if "fail" in outcomes:
        return "fail"
    if "unknown" in outcomes:
        return "unknown"
    return "pass"


def check_requirements(requirements: list[Requirement], offer: dict) -> Decision:
    """Check every requirement, then give one final answer with its checks."""
    checks = [check_requirement(requirement, offer) for requirement in requirements]
    outcomes = [check.outcome for check in checks]
    return Decision(outcome=combine_outcomes(outcomes), checks=checks)


def check_blocker(blocker: Blocker, offer: dict) -> BlockerCheck:
    """Find out if a blocker is gone. "pass" means it is gone."""
    if blocker.cleared_by is not None:
        outcome = "pass"
    elif blocker.clears_when is None:
        outcome = "fail"
    else:
        outcome = check_requirement(blocker.clears_when, offer).outcome

    return BlockerCheck(blocker=blocker, outcome=outcome)


def decide(needs: list[Requirement], blockers: list[Blocker], offer: dict) -> Decision:
    """Check the needs and the blockers together."""
    decision = check_requirements(needs, offer)
    blocker_checks = [check_blocker(blocker, offer) for blocker in blockers]
    outcomes = [decision.outcome] + [check.outcome for check in blocker_checks]

    return Decision(
        outcome=combine_outcomes(outcomes),
        checks=decision.checks,
        blocker_checks=blocker_checks,
    )

def get_status(decision: Decision, previous: Status | None) -> Status:
    """Compare the new decision with the customer's last status."""
    if decision.outcome == "fail":
        return "blocked"

    if decision.outcome == "unknown":
        return "needs_info"

    if previous in (None, "already_eligible", "newly_eligible"):
        return "already_eligible"

    return "newly_eligible"



def evaluate(case: Case, offer: Offer, previous: Status | None) -> Evaluation:
    """Give the final status of one customer for one offer."""
    if case.do_not_contact:
        return Evaluation(status="suppressed")

    decision = decide(case.needs, case.blockers, offer.facts)
    rules = check_requirements(offer.rules, case.facts)

    if rules.outcome == "fail":
        status = "ineligible"
    elif offer.rules and rules.outcome == "unknown" and decision.outcome == "pass":
        status = "needs_info"
    else:
        status = get_status(decision, previous)

    return Evaluation(status=status, decision=decision, rule_checks=rules.checks)