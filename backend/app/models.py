from datetime import datetime

from sqlalchemy import (
    CheckConstraint, Column, DateTime, ForeignKey, String, Table, Text,
    UniqueConstraint, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def created_column():
    return mapped_column(DateTime(timezone=True), server_default=func.now())


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    external_ref: Mapped[str] = mapped_column(String(64), unique=True)  # pseudonym
    department: Mapped[str | None] = mapped_column(String(100))
    created_at: Mapped[datetime] = created_column()

    submissions: Mapped[list["PromptSubmission"]] = relationship(back_populates="user")


class PromptSubmission(Base):
    __tablename__ = "prompt_submissions"
    __table_args__ = (CheckConstraint("status IN ('pending', 'allowed', 'held')"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    session_id: Mapped[str] = mapped_column(String(64))
    content_hash: Mapped[str] = mapped_column(String(64))  # never the prompt itself
    status: Mapped[str] = mapped_column(String(10), default="pending")
    created_at: Mapped[datetime] = created_column()

    user: Mapped["User"] = relationship(back_populates="submissions")
    facts: Mapped[list["Fact"]] = relationship(back_populates="submission")


class Entity(Base):
    """A node in the knowledge graph."""
    __tablename__ = "entities"
    __table_args__ = (UniqueConstraint("name", "entity_type"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    entity_type: Mapped[str] = mapped_column(String(50))


class Fact(Base):
    """An edge in the knowledge graph: subject -> predicate -> object."""
    __tablename__ = "facts"
    __table_args__ = (CheckConstraint("confidence BETWEEN 0 AND 1"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    submission_id: Mapped[int] = mapped_column(ForeignKey("prompt_submissions.id"), index=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("entities.id"), index=True)
    predicate: Mapped[str] = mapped_column(String(100))
    object_id: Mapped[int] = mapped_column(ForeignKey("entities.id"), index=True)
    confidence: Mapped[float] = mapped_column(default=1.0)
    sensitivity: Mapped[str] = mapped_column(String(20), default="internal")
    created_at: Mapped[datetime] = created_column()

    submission: Mapped["PromptSubmission"] = relationship(back_populates="facts")
    subject: Mapped["Entity"] = relationship(foreign_keys=[subject_id])
    object_entity: Mapped["Entity"] = relationship(foreign_keys=[object_id])


class ProtectedTarget(Base):
    """A secret the security team wants to guard."""
    __tablename__ = "protected_targets"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)


# Many-to-many: which facts formed the chain of clues
assessment_facts = Table(
    "assessment_facts",
    Base.metadata,
    Column("assessment_id", ForeignKey("risk_assessments.id"), primary_key=True),
    Column("fact_id", ForeignKey("facts.id"), primary_key=True),
)


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"
    __table_args__ = (
        CheckConstraint("score BETWEEN 0 AND 100"),
        CheckConstraint("decision IN ('allow', 'warn', 'block')"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    submission_id: Mapped[int] = mapped_column(ForeignKey("prompt_submissions.id"), index=True)
    target_id: Mapped[int | None] = mapped_column(ForeignKey("protected_targets.id"))
    score: Mapped[float]
    decision: Mapped[str] = mapped_column(String(10))
    attacker_inference: Mapped[str] = mapped_column(Text)
    is_public: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = created_column()

    facts: Mapped[list["Fact"]] = relationship(secondary=assessment_facts)
    alert: Mapped["Alert | None"] = relationship(back_populates="assessment")


class Alert(Base):
    __tablename__ = "alerts"
    __table_args__ = (
        CheckConstraint("status IN ('open', 'reviewing', 'resolved', 'dismissed')"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    assessment_id: Mapped[int] = mapped_column(ForeignKey("risk_assessments.id"), unique=True)
    status: Mapped[str] = mapped_column(String(10), default="open")
    created_at: Mapped[datetime] = created_column()

    assessment: Mapped["RiskAssessment"] = relationship(back_populates="alert")