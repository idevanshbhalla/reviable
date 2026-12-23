from reviable.domain.eligibility import check_requirement
from reviable.domain.explain import explain_check
from reviable.domain.models import Requirement

LABELS = {"fee_inr": "Fee", "schedule": "Schedule"}
FEE_NEED = Requirement(attribute="fee_inr", operator="lte", value=40000)
SCHEDULE_NEED = Requirement(attribute="schedule", operator="eq", value="weekend")

def test_explains_a_fee_that_is_too_high():
    check = check_requirement(FEE_NEED, {"fee_inr" : 55000})
    assert explain_check(check, LABELS) == "Fee is 55,000, customer wanted 40,000 or less."


def test_explains_a_text_value():
    check = check_requirement(SCHEDULE_NEED, {"schedule": "weekday"})
    assert explain_check(check, LABELS) == "Schedule is weekday, customer wanted weekend."

def test_explains_a_missing_fact():
    check = check_requirement(FEE_NEED, {})
    assert explain_check(check, LABELS) == "Fee is not recorded, customer wanted 40,000 or less."

    