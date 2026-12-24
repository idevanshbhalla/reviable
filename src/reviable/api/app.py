from collections.abc import Callable, Iterator
from functools import lru_cache
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from reviable.adapters.database import Store, connect
from reviable.adapters.local_ai import NoteError, read_note
from reviable.adapters.pack import Pack, load_pack
from reviable.application.describe import reasons_before, reasons_now
from reviable.application.notes import Finding, apply_findings, sort_findings
from reviable.application.recoveries import Recovery, find_recoveries
from reviable.application.sync import sync
from reviable.domain.eligibility import evaluate
from reviable.domain.models import Case, Offer

app = FastAPI(title="Reviable")
pack = load_pack("packs/education.yaml")


class Alert(BaseModel):
    """What the sales team sees."""

    id: int | None
    customer: str
    offer: str
    before: list[str]
    now: list[str]


class Handled(BaseModel):
    """A person's decision about one alert."""

    decision: Literal["approved", "dismissed"]
    done_by: str = Field(min_length=1)
    note: str = ""


@lru_cache
def get_engine() -> Engine:
    """Connect to the database once, then reuse the connection."""
    return connect()


def get_store() -> Iterator[Store]:
    """Give each request its own all-or-nothing database session."""
    with Session(get_engine()) as session, session.begin():
        yield Store(session)


StoreDep = Annotated[Store, Depends(get_store, scope="function")]
Facts = dict[str, str | int | float]


def to_alert(recovery: Recovery) -> Alert:
    """Turn a recovery into plain words."""
    return Alert(
        id=recovery.id,
        customer=recovery.customer,
        offer=recovery.offer,
        before=reasons_before(recovery, pack.labels(), pack.blockers),
        now=reasons_now(recovery, pack.labels()),
    )


def change_offer(store: Store, name: str, facts: Facts) -> tuple[Offer, Offer]:
    """Return the offer as it is, and as it would be after the change."""
    current = store.offers().get(name)
    if current is None:
        raise HTTPException(404, f"No offer called {name}")

    clean = {}
    for attribute, value in facts.items():
        if attribute not in pack.attributes:
            raise HTTPException(422, f"Unknown attribute: {attribute}")
        try:
            clean[attribute] = pack.clean(attribute, str(value))
        except ValueError as error:
            raise HTTPException(422, str(error)) from error

    return current, current.model_copy(update={"facts": {**current.facts, **clean}})


@app.get("/pack")
def get_pack() -> Pack:
    """Show the industry settings, so the screen knows the labels."""
    return pack


@app.get("/alerts")
def list_alerts(store: StoreDep) -> list[Alert]:
    """Show every alert nobody has handled yet."""
    return [to_alert(recovery) for recovery in store.open_recoveries()]


@app.post("/alerts/{id}/handle")
def handle_alert(id: int, handled: Handled, store: StoreDep) -> dict[str, str]:
    """Approve or dismiss one alert."""
    if not store.handle_recovery(id, handled.decision, handled.done_by, handled.note):
        raise HTTPException(409, "This alert is not open")
    return {"state": handled.decision}


@app.get("/offers")
def list_offers(store: StoreDep) -> dict[str, Offer]:
    """Show every offer."""
    return store.offers()


@app.patch("/offers/{name}")
def update_offer(name: str, facts: Facts, store: StoreDep) -> list[Alert]:
    """Change an offer, check everyone again, and return its open alerts."""
    _, changed = change_offer(store, name, facts)
    sync(store, store.cases(), {name: changed})
    return [to_alert(r) for r in store.open_recoveries() if r.offer == name]


@app.post("/offers/{name}/what-if")
def what_if(name: str, facts: Facts, store: StoreDep) -> list[Alert]:
    """Show who would move forward after a change, without saving it."""
    current, changed = change_offer(store, name, facts)
    recoveries = find_recoveries(store.cases(), {name: current}, {name: changed})
    return [to_alert(recovery) for recovery in recoveries]


class Note(BaseModel):
    """A short note about one conversation."""

    text: str = Field(min_length=1, max_length=5000)


class NoteResult(BaseModel):
    """What the AI found, before a person confirms it."""

    findings: list[Finding]
    unclear: list[str]


def get_reader() -> Callable:
    """Give the AI reader. Tests replace it with a fake one."""
    return read_note


@app.post("/notes/read")
def read(note: Note, reader: Annotated[Callable, Depends(get_reader)]) -> NoteResult:
    """Ask the AI what a note says, without saving anything."""
    try:
        found = reader(note.text, pack)
    except NoteError as error:
        raise HTTPException(502, str(error)) from error

    findings, unclear = sort_findings(found, note.text, pack)
    return NoteResult(findings=findings, unclear=unclear)


@app.post("/customers/{name}/findings")
def save_findings(name: str, findings: list[Finding], store: StoreDep) -> list[str]:
    """Save what a person confirmed, and return the offers that fit now."""
    try:
        case = apply_findings(store.cases().get(name, Case()), findings, pack)
    except ValueError as error:
        raise HTTPException(422, str(error)) from error

    offers = store.offers()
    sync(store, {name: case}, offers)
    return [
        offer
        for offer, details in offers.items()
        if evaluate(case, details, None).status == "already_eligible"
    ]