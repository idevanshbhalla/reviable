from reviable.application.recoveries import Recovery
from reviable.domain.eligibility import evaluate
from reviable.domain.models import Case, Offer


def sync(store, cases: dict[str, Case], offers: dict[str, Offer]) -> list[Recovery]:
    """Save the latest data, check everyone again, and return the new alerts."""
    new_customers = {name for name, case in cases.items() if store.save_case(name, case)}
    for name, offer in offers.items():
        store.save_offer(name, offer)

    recoveries = []
    for customer, case in cases.items():
        for name, offer in offers.items():
            before = store.last_evaluation(customer, name)
            if before is not None:
                previous = before.status
            elif customer in new_customers:
                previous = None
            else:
                previous = "blocked"

            after = evaluate(case, offer, previous)
            store.save_evaluation(customer, name, after)

            if after.status == "newly_eligible":
                recovery = Recovery(
                    customer=customer, offer=name, before=before, after=after
                )
                store.add_recovery(recovery)
                recoveries.append(recovery)
            elif after.status != "already_eligible":
                store.expire_recovery(customer, name)

    return recoveries