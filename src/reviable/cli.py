from reviable.adapters.pack import load_pack
from reviable.adapters.spreadsheet import load_cases, load_offers
from reviable.application.recoveries import find_recoveries
from reviable.domain.explain import explain_check


def main() -> None:
    """Show which customers can move forward after the offers changed."""
    pack = load_pack("packs/education.yaml")
    cases = load_cases("data/customers.csv", pack)
    old_offers = load_offers("data/offers_old.csv", pack)
    new_offers = load_offers("data/offers_new.csv", pack)

    recoveries = find_recoveries(cases, old_offers, new_offers)
    print(f"{len(recoveries)} of {len(cases)} customers can move forward")

    for recovery in recoveries:
        print(f"\n{recovery.customer} -> {recovery.offer}")

        if recovery.before is None:
            print("  Before: this offer did not exist")
        else:
            for check in recovery.before.decision.checks:
                if check.outcome != "pass":
                    print(f"  Before: {explain_check(check, pack.labels())}")

        for check in recovery.after.decision.checks:
            print(f"  Now:    {explain_check(check, pack.labels())}")