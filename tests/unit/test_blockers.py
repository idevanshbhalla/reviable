from reviable.domain.eligibility import decide, get_status
from reviable.domain.models import Blocker, Requirement

NEEDS = [Requirement(attribute="fee_inr", operator="lte", value=40000)]
OFFER = {"fee_inr": 38000}

NO_INSTALMENTS = Blocker(
    code="no_instalments",
    clears_when=Requirement(attribute="instalments", operator="eq", value="yes"),
)


def test_waiting_for_a_parent_blocks_the_customer():
    waiting = Blocker(code="parent_approval")
    decision = decide(NEEDS, [waiting], OFFER)

    assert decision.outcome == "fail"
    assert decision.checks[0].outcome == "pass"
    assert decision.blocker_checks[0].blocker.code == "parent_approval"


def test_customer_moves_forward_when_a_person_clears_the_blocker():
    cleared = Blocker(code="parent_approval", cleared_by="counsellor_7")
    decision = decide(NEEDS, [cleared], OFFER)

    assert get_status(decision, previous="blocked") == "newly_eligible"


def test_blocker_clears_when_the_offer_changes():
    before = decide(NEEDS, [NO_INSTALMENTS], {"fee_inr": 38000, "instalments": "no"})
    after = decide(NEEDS, [NO_INSTALMENTS], {"fee_inr": 38000, "instalments": "yes"})

    assert before.outcome == "fail"
    assert after.outcome == "pass"


def test_blocker_is_unknown_when_the_fact_is_missing():
    decision = decide(NEEDS, [NO_INSTALMENTS], OFFER)
    assert decision.outcome == "unknown"


def test_open_blocker_wins_over_a_missing_fact():
    waiting = Blocker(code="parent_approval")
    decision = decide(NEEDS, [waiting, NO_INSTALMENTS], OFFER)
    assert decision.outcome == "fail"