from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import List, Optional

from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utcnow() -> datetime:
    return datetime.utcnow()


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    phone_number: Mapped[Optional[str]] = mapped_column(String(32))
    auth_provider: Mapped[str] = mapped_column(String(32), default="password")
    onboarding_completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    health_profile: Mapped[Optional["HealthProfile"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    plan_versions: Mapped[List["PlanVersion"]] = relationship(back_populates="user")
    walk_sessions: Mapped[List["WalkSession"]] = relationship(back_populates="user")
    reminders: Mapped[List["ReminderNotification"]] = relationship(back_populates="user")
    badges: Mapped[List["BadgeGrant"]] = relationship(back_populates="user")
    export_requests: Mapped[List["ExportRequest"]] = relationship(back_populates="user")


class HealthProfile(Base):
    __tablename__ = "health_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    weight_kg: Mapped[Optional[float]] = mapped_column(Numeric(5, 2))
    height_cm: Mapped[Optional[float]] = mapped_column(Numeric(5, 2))
    birthdate: Mapped[Optional[date]] = mapped_column(Date())
    biological_sex: Mapped[Optional[str]] = mapped_column(String(32))
    fitness_level: Mapped[Optional[str]] = mapped_column(String(32))
    goals: Mapped[Optional[dict]] = mapped_column(JSONB)
    last_recalculated_plan_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user: Mapped["User"] = relationship(back_populates="health_profile")


class PlanVersion(Base):
    __tablename__ = "plan_versions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    version: Mapped[int] = mapped_column(Integer, default=1)
    schedule: Mapped[dict] = mapped_column(JSONB)
    intensity: Mapped[Optional[str]] = mapped_column(String(32))
    next_review_at: Mapped[Optional[date]] = mapped_column(Date())
    status: Mapped[str] = mapped_column(String(32), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user: Mapped["User"] = relationship(back_populates="plan_versions")
    reminders: Mapped[List["ReminderNotification"]] = relationship(back_populates="plan_version")
    sessions: Mapped[List["WalkSession"]] = relationship(back_populates="plan_version")


class WalkSession(Base):
    __tablename__ = "walk_sessions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    plan_version_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("plan_versions.id", ondelete="SET NULL"), nullable=True
    )
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    duration_min: Mapped[Optional[float]] = mapped_column(Numeric(6, 2))
    distance_km: Mapped[Optional[float]] = mapped_column(Numeric(6, 3))
    steps: Mapped[Optional[int]] = mapped_column(Integer)
    calories: Mapped[Optional[int]] = mapped_column(Integer)
    intensity: Mapped[Optional[str]] = mapped_column(String(32))
    source: Mapped[str] = mapped_column(String(32), nullable=False)
    sync_status: Mapped[str] = mapped_column(String(32), default="pending")
    raw_trace: Mapped[Optional[dict]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="walk_sessions")
    plan_version: Mapped[Optional["PlanVersion"]] = relationship(back_populates="sessions")
    badge_grants: Mapped[List["BadgeGrant"]] = relationship(back_populates="source_session")


class ReminderNotification(Base):
    __tablename__ = "reminder_notifications"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    plan_version_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("plan_versions.id", ondelete="SET NULL"), nullable=True
    )
    scheduled_for: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="scheduled")
    snoozed_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    payload: Mapped[Optional[dict]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="reminders")
    plan_version: Mapped[Optional["PlanVersion"]] = relationship(back_populates="reminders")


class BadgeCatalog(Base):
    __tablename__ = "badge_catalog"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    criterion_type: Mapped[str] = mapped_column(String(64), nullable=False)
    threshold_value: Mapped[Optional[float]] = mapped_column(Numeric(10, 2))
    icon_url: Mapped[Optional[str]] = mapped_column(String(512))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    grants: Mapped[List["BadgeGrant"]] = relationship(back_populates="badge")


class BadgeGrant(Base):
    __tablename__ = "badge_grants"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    badge_id: Mapped[str] = mapped_column(ForeignKey("badge_catalog.id", ondelete="CASCADE"))
    earned_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    progress_pct: Mapped[Optional[float]] = mapped_column(Numeric(5, 2))
    source_session_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("walk_sessions.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user: Mapped["User"] = relationship(back_populates="badges")
    badge: Mapped["BadgeCatalog"] = relationship(back_populates="grants")
    source_session: Mapped[Optional["WalkSession"]] = relationship(back_populates="badge_grants")


class ExportRequest(Base):
    __tablename__ = "export_requests"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    format: Mapped[str] = mapped_column(String(16), nullable=False)
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(32), default="pending")
    download_url: Mapped[Optional[str]] = mapped_column(String(512))
    failure_reason: Mapped[Optional[str]] = mapped_column(Text)

    user: Mapped["User"] = relationship(back_populates="export_requests")
