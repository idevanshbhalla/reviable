import csv

from reviable.adapters.pack import Pack
from reviable.domain.models import Blocker, Case, Offer, Requirement


def read_rows(path: str, name_column: str) -> dict[str, dict]:
    """Read a CSV file. Each row is stored under its name."""
    rows = {}
    with open(path, newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            name = row[name_column].strip()
            if name in rows:
                raise ValueError(f"{name} appears twice in {path}")
            rows[name] = row
    return rows


def read_facts(row: dict, pack: Pack, prefix: str = "") -> dict:
    """Pick the filled cells that the pack knows, and clean them."""
    facts = {}
    for attribute in pack.attributes:
        text = row.get(prefix + attribute) or ""
        if text.strip():
            facts[attribute] = pack.clean(attribute, text)
    return facts


def read_requirements(row: dict, pack: Pack, prefix: str) -> list[Requirement]:
    """Turn columns such as need_fee_inr into requirements."""
    return [
        Requirement(
            attribute=attribute,
            operator=pack.attributes[attribute].operator,
            value=value,
        )
        for attribute, value in read_facts(row, pack, prefix).items()
    ]


def read_blockers(row: dict, pack: Pack) -> list[Blocker]:
    """Read blocker codes, separated by a semicolon."""
    codes = [code.strip() for code in (row.get("blockers") or "").split(";")]
    codes = [code for code in codes if code]
    for code in codes:
        if code not in pack.blockers:
            raise ValueError(f"Unknown blocker: {code}")
    return [Blocker(code=code) for code in codes]


def load_cases(path: str, pack: Pack) -> dict[str, Case]:
    """Read customers from a CSV file."""
    return {
        name: Case(
            needs=read_requirements(row, pack, prefix="need_"),
            blockers=read_blockers(row, pack),
            facts=read_facts(row, pack),
            do_not_contact=(row.get("do_not_contact") or "").strip().lower() == "yes",
        )
        for name, row in read_rows(path, "customer").items()
    }


def load_offers(path: str, pack: Pack) -> dict[str, Offer]:
    """Read offers from a CSV file."""
    return {
        name: Offer(
            facts=read_facts(row, pack),
            rules=read_requirements(row, pack, prefix="rule_"),
        )
        for name, row in read_rows(path, "offer").items()
    }