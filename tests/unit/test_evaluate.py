from reviable.domain.eligibility import evaluate
from reviable.domain.models import Blocker, Case, Offer, Requirement

NEEDS = [Requirement(attribute="fee_inr", operator="lte", value=40000)]
GRADUATES_ONLY = Requirement(attribute="education", operator="eq", value="graduate")
COURSE = Offer(facts={"fee_inr": 38000}, rules=[GRADUATES_ONLY])


def test_graduate_who_was_blocked_can_move_forward():
    case = Case(needs=NEEDS, facts={"education": "graduate"})
    assert evaluate(case, COURSE, previous="blocked").status == "newly_eligible"


def test_customer_who_fails_an_offer_rule_is_ineligible():
    case = Case(needs=NEEDS, facts={"education": "school"})
    result = evaluate(case, COURSE, previous="blocked")

    assert result.status == "ineligible"
    assert result.rule_checks[0].actual == "school"


def test_missing_customer_fact_needs_info():
    case = Case(needs=NEEDS)
    assert evaluate(case, COURSE, previous="blocked").status == "needs_info"


def test_open_blocker_still_blocks():
    case = Case(
        needs=NEEDS,
        facts={"education": "graduate"},
        blockers=[Blocker(code="parent_approval")],
    )
    assert evaluate(case, COURSE, previous=None).status == "blocked"


def test_customer_who_later_graduates_is_newly_eligible():
    case = Case(needs=NEEDS, facts={"education": "graduate"})
    assert evaluate(case, COURSE, previous="ineligible").status == "newly_eligible"


def test_offer_without_rules_accepts_everyone():
    case = Case(needs=NEEDS)
    offer = Offer(facts={"fee_inr": 38000})
    assert evaluate(case, offer, previous="blocked").status == "newly_eligible"


def test_do_not_contact_always_wins():
    case = Case(needs=NEEDS, facts={"education": "graduate"}, do_not_contact=True)
    assert evaluate(case, COURSE, previous="blocked").status == "suppressed"