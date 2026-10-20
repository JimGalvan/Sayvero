from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from functools import partial
from typing import Literal

from pydantic import BaseModel
from sqlalchemy import JSON, ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.types import DateTime, TypeDecorator

from sayvero.constants import CATEGORY_MAX_LENGTH, ID_LENGTH, IMPORTANCE_MAX_LENGTH
from sayvero.id_utils import IdUtils

utc_now = partial(datetime.now, UTC)


# TODO: Remove when moving off SQLite; use DateTime(timezone=True) instead.
class UTCDateTime(TypeDecorator):
    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value:
            return value.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, value, dialect):
        if value:
            return value.replace(tzinfo=UTC)


class Base(DeclarativeBase):
    id: Mapped[str] = mapped_column(String(ID_LENGTH), primary_key=True, default=IdUtils.generate_id)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now)


class PatternEntity(Base):
    __tablename__ = "patterns"
    pattern: Mapped[str] = mapped_column(Text)
    alternative: Mapped[str] = mapped_column(Text)
    findings: Mapped[list["FindingEntity"]] = relationship(back_populates="pattern", cascade="all, delete-orphan")


class FindingEntity(Base):
    __tablename__ = "findings"
    original: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(CATEGORY_MAX_LENGTH))
    alternatives: Mapped[list[str]] = mapped_column(JSON)
    explanation: Mapped[str] = mapped_column(Text)
    importance: Mapped[str] = mapped_column(String(IMPORTANCE_MAX_LENGTH))
    utterance: Mapped[str] = mapped_column(Text)
    utterance_alternative: Mapped[str] = mapped_column(Text)
    spoken_at: Mapped[datetime] = mapped_column(UTCDateTime(), index=True)
    pattern_id: Mapped[str | None] = mapped_column(String(ID_LENGTH), ForeignKey("patterns.id"), index=True)
    pattern: Mapped[PatternEntity | None] = relationship(back_populates="findings")


@dataclass
class BeeEvent:
    type: str


@dataclass
class NewUtterance(BeeEvent):
    conversation_uuid: str
    id: int
    sample_id: str
    start: float
    end: float
    text: str
    spoken_at: datetime

    @classmethod
    def from_payload(cls, payload: dict) -> "NewUtterance":
        utterance = payload["utterance"]
        return cls(
            type=payload["type"],
            conversation_uuid=payload["conversation_uuid"],
            id=utterance["id"],
            sample_id=utterance["sample_id"],
            start=utterance["start"],
            end=utterance["end"],
            text=utterance["text"],
            spoken_at=datetime.fromisoformat(utterance["spoken_at"]),
        )


class FindingCategory(StrEnum):
    GRAMMAR = "Grammar"
    VERB_TENSE = "Verb tense"
    PREPOSITION = "Preposition"
    WORD_CHOICE = "Word choice"
    WORD_ORDER = "Word order"
    COLLOCATION = "Collocation"
    UNNATURAL_PHRASING = "Unnatural phrasing"


class Finding(BaseModel):
    original: str
    category: FindingCategory
    alternative: str
    explanation: str
    importance: Literal["high", "medium", "low"]
    utterance_alternative: str


class AnalysisResult(BaseModel):
    findings: list[Finding]


class PatternSort(StrEnum):
    FREQUENT = "frequent"
    RECENT = "recent"


class PatternDto(BaseModel):
    id: str
    frequency: int
    pattern: str
    pattern_alternative: str
    category: str
    original: str
    utterance: str
    utterance_alternative: str
    spoken_at: datetime

    @classmethod
    def from_entities(cls, pattern: PatternEntity, latest_finding: FindingEntity, frequency: int) -> "PatternDto":
        return cls(
            id=pattern.id,
            frequency=frequency,
            pattern=pattern.pattern,
            pattern_alternative=pattern.alternative,
            category=latest_finding.category,
            original=latest_finding.original,
            utterance=latest_finding.utterance,
            utterance_alternative=latest_finding.utterance_alternative,
            spoken_at=latest_finding.spoken_at,
        )
