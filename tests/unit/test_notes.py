import pytest

from reviable.adapters.pack import load_pack
from reviable.application.notes import Finding, apply_findings, sort_findings
from reviable.domain.models import Case

PACK = load_pack("packs/education.yaml")
NOTE = "Asha can pay up to 40k and wants weekends. Her father has to agree."

BUDGET = Finding(kind="need", name="fee_inr", quote="up to 40k", value="40000")
FATHER = Finding(
    kind="blocker", name="parent_approval", quote="father has to agree", value=""
)


def test_good_findings_are_kept():
    assert sort_findings([BUDGET, FATHER], NOTE, PACK) == ([BUDGET, FATHER], [])


@pytest.mark.parametrize(
    "change",
    [
        {"quote": "up to 90k"},
        {"quote": ""},
        {"name": "favourite_colour"},
        {"value": "cheap"},
    ],
)
def test_bad_findings_are_not_trusted(change):
    bad = BUDGET.model_copy(update=change)
    assert sort_findings([bad], NOTE, PACK) == ([], [bad.quote])


def test_a_new_budget_replaces_the_old_one():
    case = apply_findings(Case(), [BUDGET, FATHER], PACK)
    raised = BUDGET.model_copy(update={"value": "60000"})
    case = apply_findings(case, [raised], PACK)

    assert [need.value for need in case.needs] == [60000]
    assert [blocker.code for blocker in case.blockers] == ["parent_approval"]