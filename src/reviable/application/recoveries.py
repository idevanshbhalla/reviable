from pydantic import BaseModel

from reviable.domain.eligibility import evaluate
from reviable.domain.models import Case, Evaluation, Offer


class Recovery(BaseModel):
    """A customer who was stuck and can now move forward."""
    id : int | None = None
    customer: str
    offer: str
    before: Evaluation | None
    after: Evaluation


def find_recoveries(
    cases: dict[str, Case],
    old_offers: dict[str, Offer],
    new_offers: dict[str, Offer],
) -> list[Recovery]:
    """Check every customer against the old and the new offers."""
    recoveries = []

    for customer, case in cases.items():
        for name, offer in new_offers.items():
            if name in old_offers:
                before = evaluate(case, old_offers[name], previous=None)
                previous = before.status
            else:
                before = None
                previous = "blocked"

            after = evaluate(case, offer, previous)
            if after.status == "newly_eligible":
                recoveries.append(
                    Recovery(customer=customer, offer=name, before=before, after=after)
                )

    return recoveries