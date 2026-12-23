import pytest

from reviable.adapters.pack import load_pack
from reviable.adapters.spreadsheet import load_cases, load_offers
from reviable.application.recoveries import find_recoveries

PACK = load_pack("packs/education.yaml")


def test_numbers_with_commas_are_cleaned():
    assert PACK.clean("fee_inr", "38,000") == 38000


def test_a_wrong_number_gives_a_clear_error():
    with pytest.raises(ValueError, match="fee_inr should be a number"):
        PACK.clean("fee_inr", "ask at office")


def test_sample_data_finds_the_right_customers():
    recoveries = find_recoveries(
        load_cases("data/customers.csv", PACK),
        load_offers("data/offers_old.csv", PACK),
        load_offers("data/offers_new.csv", PACK),
    )
    found = [(recovery.customer, recovery.offer) for recovery in recoveries]
    assert found == [("Asha", "Data Analytics"), ("Dev", "Python Basics")]


def test_nothing_changes_when_offers_stay_the_same():
    offers = load_offers("data/offers_new.csv", PACK)
    assert find_recoveries(load_cases("data/customers.csv", PACK), offers, offers) == []