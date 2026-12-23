import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from reviable.adapters.database import Base, Store, connect
from reviable.application.sync import sync
from reviable.domain.models import Case, Offer, Requirement

NEED = Requirement(attribute="fee_inr", operator="lte", value=40000)
ASHA = {"Asha": Case(needs=[NEED])}


def course(fee):
    return {"Data Analytics": Offer(facts={"fee_inr": fee})}


@pytest.fixture
def store():
    """Give each test its own empty tables, then undo everything."""
    with connect().connect() as connection:
        connection.execute(text("CREATE SCHEMA test_run"))
        connection.execute(text("SET LOCAL search_path TO test_run"))
        Base.metadata.create_all(connection)
        yield Store(Session(connection))
        connection.rollback()


def test_fee_drop_creates_one_alert(store):
    assert sync(store, ASHA, course(55000)) == []

    recoveries = sync(store, ASHA, course(38000))
    assert [recovery.customer for recovery in recoveries] == ["Asha"]
    assert recoveries[0].before.status == "blocked"


def test_loading_the_same_file_again_does_not_alert_twice(store):
    sync(store, ASHA, course(55000))
    sync(store, ASHA, course(38000))

    assert sync(store, ASHA, course(38000)) == []
    assert len(store.open_recoveries()) == 1


def test_fee_rise_closes_the_alert(store):
    sync(store, ASHA, course(55000))
    sync(store, ASHA, course(38000))
    sync(store, ASHA, course(55000))

    assert store.open_recoveries() == []


def test_a_new_offer_creates_an_alert_for_an_existing_customer(store):
    sync(store, ASHA, course(55000))
    recoveries = sync(store, ASHA, {"Python Basics": Offer(facts={"fee_inr": 20000})})

    assert recoveries[0].offer == "Python Basics"
    assert recoveries[0].before is None