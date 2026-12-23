import os
from datetime import datetime

from sqlalchemy import (
    Engine,
    ForeignKey,
    Index,
    create_engine,
    func,
    select,
    text,
    update,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from reviable.application.recoveries import Recovery
from reviable.domain.models import Case, Evaluation, Offer

LOCAL_DATABASE = "postgresql+psycopg://reviable:reviable@127.0.0.1:5433/reviable"


class Base(DeclarativeBase):
    """The parent of every table."""


class CaseRow(Base):
    __tablename__ = "cases"

    customer: Mapped[str] = mapped_column(primary_key=True)
    data: Mapped[dict] = mapped_column(JSONB)


class OfferRow(Base):
    __tablename__ = "offers"

    offer: Mapped[str] = mapped_column(primary_key=True)
    data: Mapped[dict] = mapped_column(JSONB)


class EvaluationRow(Base):
    """The latest answer for one customer and one offer."""

    __tablename__ = "evaluations"

    customer: Mapped[str] = mapped_column(ForeignKey("cases.customer"), primary_key=True)
    offer: Mapped[str] = mapped_column(ForeignKey("offers.offer"), primary_key=True)
    data: Mapped[dict] = mapped_column(JSONB)


class RecoveryRow(Base):
    """An alert for the sales team."""

    __tablename__ = "recoveries"
    __table_args__ = (
        Index(
            "one_open_recovery",
            "customer",
            "offer",
            unique=True,
            postgresql_where=text("state = 'new'"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    customer: Mapped[str] = mapped_column(ForeignKey("cases.customer"))
    offer: Mapped[str] = mapped_column(ForeignKey("offers.offer"))
    state: Mapped[str] = mapped_column(default="new")
    data: Mapped[dict] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

class ActionRow(Base):
    """Who handled an alert, and what they decided."""

    __tablename__ = "actions"

    recovery_id: Mapped[int] = mapped_column(
        ForeignKey("recoveries.id"), primary_key=True
    )
    decision: Mapped[str]
    done_by: Mapped[str]
    note: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


def connect() -> Engine:
    """Open the database and create any missing tables."""
    engine = create_engine(os.environ.get("DATABASE_URL", LOCAL_DATABASE))
    Base.metadata.create_all(engine)
    return engine


class Store:
    """Saves and reads our objects, so other code never sees SQL."""

    def __init__(self, session: Session):
        self.session = session

    def save_case(self, customer: str, case: Case) -> bool:
        """Save a customer. Return True if we have never seen them before."""
        is_new = self.session.get(CaseRow, customer) is None
        self.session.merge(CaseRow(customer=customer, data=case.model_dump()))
        self.session.flush()
        return is_new

    def save_offer(self, name: str, offer: Offer) -> None:
        """Save an offer, replacing the old version."""
        self.session.merge(OfferRow(offer=name, data=offer.model_dump()))
        self.session.flush()

    def last_evaluation(self, customer: str, offer: str) -> Evaluation | None:
        """Read the last answer, or None if we never checked this pair."""
        row = self.session.get(EvaluationRow, (customer, offer))
        return Evaluation.model_validate(row.data) if row else None

    def save_evaluation(self, customer: str, offer: str, evaluation: Evaluation) -> None:
        """Remember the latest answer."""
        self.session.merge(
            EvaluationRow(customer=customer, offer=offer, data=evaluation.model_dump())
        )

    def add_recovery(self, recovery: Recovery) -> None:
        """Save a new alert."""
        self.session.add(
            RecoveryRow(
                customer=recovery.customer,
                offer=recovery.offer,
                data=recovery.model_dump(),
            )
        )

    def expire_recovery(self, customer: str, offer: str) -> None:
        """Close an open alert that is no longer true."""
        self.session.execute(
            update(RecoveryRow)
            .where(
                RecoveryRow.customer == customer,
                RecoveryRow.offer == offer,
                RecoveryRow.state == "new",
            )
            .values(state="expired")
        )

    def open_recoveries(self) -> list[Recovery]:
        """Read every alert that nobody has handled yet."""
        rows = self.session.scalars(
            select(RecoveryRow).where(RecoveryRow.state == "new").order_by(RecoveryRow.id)
        )
        return [Recovery.model_validate({**row.data, "id": row.id}) for row in rows]

    def handle_recovery(self, id: int, decision: str, done_by: str, note: str) -> bool:
        """Approve or dismiss an open alert. Return False if it is not open."""
        handled = self.session.execute(
            update(RecoveryRow)
            .where(RecoveryRow.id == id, RecoveryRow.state == "new")
            .values(state=decision)
            .returning(RecoveryRow.id)
        ).first()
        if handled is None:
            return False

        self.session.add(
            ActionRow(recovery_id=id, decision=decision, done_by=done_by, note=note)
        )
        self.session.flush()
        return True

    def cases(self) -> dict[str, Case]:
        """Read every customer."""
        rows = self.session.scalars(select(CaseRow).order_by(CaseRow.customer))
        return {row.customer: Case.model_validate(row.data) for row in rows}

    def offers(self) -> dict[str, Offer]:
        """Read every offer."""
        rows = self.session.scalars(select(OfferRow).order_by(OfferRow.offer))
        return {row.offer: Offer.model_validate(row.data) for row in rows}