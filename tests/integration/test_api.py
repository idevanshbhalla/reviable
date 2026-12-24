import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from reviable.adapters.database import Base, Store, connect
from reviable.api.app import app, get_reader, get_store
from reviable.application.notes import Finding
from reviable.application.sync import sync
from reviable.domain.models import Case, Offer, Requirement

NEED = Requirement(attribute="fee_inr", operator="lte", value=40000)
APPROVE = {"decision": "approved", "done_by": "Meera"}


@pytest.fixture
def client():
    """Start with one blocked customer, then undo everything."""
    with connect().connect() as connection:
        connection.execute(text("CREATE SCHEMA test_run"))
        connection.execute(text("SET LOCAL search_path TO test_run"))
        Base.metadata.create_all(connection)

        store = Store(Session(connection))
        sync(store, {"Asha": Case(needs=[NEED])}, {"Python": Offer(facts={"fee_inr": 55000})})

        app.dependency_overrides[get_store] = lambda: store
        yield TestClient(app)
        app.dependency_overrides.clear()
        connection.rollback()


def test_fee_drop_creates_an_alert_with_proof(client):
    client.patch("/offers/Python", json={"fee_inr": "38,000"})
    alert = client.get("/alerts").json()[0]

    assert alert["customer"] == "Asha"
    assert alert["before"] == ["Fee is 55,000, customer wanted 40,000 or less."]
    assert alert["now"] == ["Fee is 38,000, customer wanted 40,000 or less."]


def test_what_if_does_not_save_anything(client):
    result = client.post("/offers/Python/what-if", json={"fee_inr": 38000}).json()

    assert [alert["customer"] for alert in result] == ["Asha"]
    assert client.get("/alerts").json() == []
    assert client.get("/offers").json()["Python"]["facts"] == {"fee_inr": 55000}


def test_an_alert_can_be_handled_only_once(client):
    alert = client.patch("/offers/Python", json={"fee_inr": 38000}).json()[0]
    url = f"/alerts/{alert['id']}/handle"

    assert client.post(url, json=APPROVE).status_code == 200
    assert client.post(url, json=APPROVE).status_code == 409
    assert client.get("/alerts").json() == []


def test_wrong_input_is_refused(client):
    assert client.patch("/offers/Java", json={"fee_inr": 1}).status_code == 404
    assert client.patch("/offers/Python", json={"colour": "red"}).status_code == 422
    assert client.patch("/offers/Python", json={"fee_inr": "ask"}).status_code == 422



def test_screen_can_read_the_labels(client):
    pack = client.get("/pack").json()

    assert pack["attributes"]["fee_inr"]["label"] == "Fee"


def test_a_note_is_read_but_not_saved(client):
    finding = {"kind": "need", "name": "fee_inr", "quote": "60k is fine", "value": "60000"}
    app.dependency_overrides[get_reader] = lambda: lambda note, pack: [Finding(**finding)]
    result = client.post("/notes/read", json={"text": "Asha says 60k is fine"}).json()

    assert result == {"findings": [finding], "unclear": []}
    assert client.get("/alerts").json() == []


def test_confirmed_findings_can_bring_a_customer_back(client):
    finding = {"kind": "need", "name": "fee_inr", "quote": "60k is fine", "value": "60000"}
    fits = client.post("/customers/Asha/findings", json=[finding]).json()

    assert fits == ["Python"]
    assert [alert["customer"] for alert in client.get("/alerts").json()] == ["Asha"]