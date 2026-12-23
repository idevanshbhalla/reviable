from reviable.domain.eligibility import check_requirements, get_status
from reviable.domain.models import Requirement

NEEDS = [
    Requirement(attribute="schedule", operator="eq", value="weekend"),
    Requirement(attribute="fee_inr", operator="lte", value=40000),
]

HIGH_FEE = {"schedule": "weekend", "fee_inr": 55000}
LOW_FEE = {"schedule": "weekend", "fee_inr": 38000}

def test_fee_drop_makes_a_blocked_customer_newly_eligible():
    old_status = get_status(check_requirements(NEEDS, HIGH_FEE), previous=None)
    new_status = get_status(check_requirements(NEEDS, LOW_FEE), previous=old_status)

    assert old_status == "blocked"
    assert new_status == "newly_eligible"


def test_checking_again_does_not_alert_twice():
    decision = check_requirements(NEEDS, LOW_FEE)
    assert get_status(decision, previous="newly_eligible") == "already_eligible"


def test_first_check_is_not_an_alert():
    decision = check_requirements(NEEDS, LOW_FEE)
    assert get_status(decision, previous=None) == "already_eligible"


def test_missing_fee_needs_info():
    decision = check_requirements(NEEDS, {"schedule": "weekend"})
    assert get_status(decision, previous="blocked") == "needs_info"


def test_fee_rise_blocks_the_customer_again():
    decision = check_requirements(NEEDS, HIGH_FEE)
    assert get_status(decision, previous="already_eligible") == "blocked"