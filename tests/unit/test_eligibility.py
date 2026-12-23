from reviable.domain.eligibility import check_requirement, check_value
from reviable.domain.models import Requirement
from reviable.domain.eligibility import check_requirement, check_requirements, check_value



def test_free_within_budget_passes():
    assert check_value(actual=38000, operator="lte", wanted=40000) == "pass"


def test_fee_over_budget_fails():
    assert check_value(actual=45000, operator="lte", wanted=40000) == "fail"


def test_missing_fee_is_unknown():
    assert check_value(actual=None, operator="lte", wanted=40000) == "unknown"


def test_weekend_batch_matches():
    assert check_value(actual="weekend", operator="eq", wanted="weekend") == "pass"


def test_requirement_is_checked_against_an_offer():
    requirement = Requirement(attribute="schedule", operator="eq", value="weekend")
    offer = {"schedule": "weekend", "fee_inr": 38000}
    assert check_requirement(requirement, offer).outcome == "pass"

def test_requirement_with_no_fee_recorded():
    requirement = Requirement(attribute="fee_inr", operator="lte", value=40000)
    offer = {"schedule": "weekend"}
    assert check_requirement(requirement, offer).outcome == "unknown"


CUSTOMER_NEEDS = [Requirement(attribute="schedule", operator="eq", value="weekend"), Requirement(attribute="fee_inr", operator="lte", value=40000)]

def test_all_requirements_met_passes():
    offer = {"schedule" : "weekend", "fee_inr" : 38000}
    assert check_requirements(CUSTOMER_NEEDS, offer).outcome == "pass"

def test_one_missing_fact_is_unknown():
    offer = {"schedule" : "weekend"}
    assert check_requirements(CUSTOMER_NEEDS, offer).outcome == "unknown"

def test_fail_wins_over_unknown():
    offer = {"fee_inr": 55000}
    assert check_requirements(CUSTOMER_NEEDS, offer).outcome == "fail"


def test_no_requirements_recorded_is_unknown():
    offer = {"schedule": "weekend", "fee_inr": 38000}
    assert check_requirements([], offer).outcome == "unknown"

def test_decision_showss_which_requirement_failed():
    offer = {"schedule": "weekend", "fee_inr" : 55000}
    decision = check_requirements(CUSTOMER_NEEDS, offer)

    assert decision.outcome == "fail"
    assert decision.checks[0].outcome == "pass"
    assert decision.checks[1].outcome == "fail"
    assert decision.checks[1].actual == 55000