import argparse

from sqlalchemy.orm import Session

from reviable.adapters.database import Store, connect
from reviable.adapters.pack import load_pack
from reviable.adapters.spreadsheet import load_cases, load_offers
from reviable.application.recoveries import Recovery
from reviable.application.sync import sync
from reviable.domain.explain import explain_check


def show(recovery: Recovery, labels: dict[str, str]) -> None:
    """Print one alert with its proof."""
    print(f"\n{recovery.customer} -> {recovery.offer}")

    if recovery.before is None:
        print("  Before: this offer did not exist")
    elif recovery.before.decision is not None:
        for check in recovery.before.decision.checks:
            if check.outcome != "pass":
                print(f"  Before: {explain_check(check, labels)}")

    for check in recovery.after.decision.checks:
        print(f"  Now:    {explain_check(check, labels)}")


def main() -> None:
    """Read the command and run it."""
    parser = argparse.ArgumentParser(prog="reviable")
    commands = parser.add_subparsers(dest="command", required=True)
    load = commands.add_parser("load", help="load an offers file and check everyone")
    load.add_argument("offers")
    load.add_argument("--customers", default="data/customers.csv")
    commands.add_parser("list", help="show the alerts nobody has handled yet")
    args = parser.parse_args()

    pack = load_pack("packs/education.yaml")
    with Session(connect()) as session, session.begin():
        store = Store(session)

        if args.command == "load":
            cases = load_cases(args.customers, pack)
            recoveries = sync(store, cases, load_offers(args.offers, pack))
            print(f"{len(recoveries)} new alerts")
        else:
            recoveries = store.open_recoveries()
            print(f"{len(recoveries)} open alerts")

        for recovery in recoveries:
            show(recovery, pack.labels())