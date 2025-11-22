from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class UserBase(BaseModel):
    email: str
    phone_number: Optional[str] = None
    auth_provider: str = "password"
    onboarding_completed_at: Optional[datetime] = None


class UserRead(UserBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class HealthProfileBase(BaseModel):
    weight_kg: Optional[float] = Field(default=None, ge=0)
    height_cm: Optional[float] = Field(default=None, ge=0)
    birthdate: Optional[date] = None
    biological_sex: Optional[str] = None
    fitness_level: Optional[str] = None
    goals: Optional[dict] = None


class HealthProfileRead(HealthProfileBase):
    user_id: uuid.UUID
    last_recalculated_plan_at: Optional[datetime] = None
    created_at: datetime


class PlanVersionBase(BaseModel):
    schedule: dict
    intensity: Optional[str] = None
    next_review_at: Optional[date] = None
    status: str = "active"


class PlanVersionRead(PlanVersionBase):
    id: uuid.UUID
    user_id: uuid.UUID
    version: int
    created_at: datetime


class WalkSessionBase(BaseModel):
    plan_version_id: Optional[uuid.UUID] = None
    started_at: datetime
    ended_at: Optional[datetime] = None
    duration_min: Optional[float] = None
    distance_km: Optional[float] = None
    steps: Optional[int] = None
    calories: Optional[int] = None
    intensity: Optional[str] = None
    source: str
    sync_status: str = "pending"
    raw_trace: Optional[dict] = None


class WalkSessionRead(WalkSessionBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class ReminderNotificationBase(BaseModel):
    plan_version_id: Optional[uuid.UUID] = None
    scheduled_for: datetime
    channel: str
    status: str = "scheduled"
    snoozed_until: Optional[datetime] = None
    payload: Optional[dict] = None


class ReminderNotificationRead(ReminderNotificationBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class BadgeCatalogRead(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    criterion_type: str
    threshold_value: Optional[float] = None
    icon_url: Optional[str] = None
    created_at: datetime


class BadgeGrantRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    badge_id: str
    earned_at: Optional[datetime] = None
    progress_pct: Optional[float] = None
    source_session_id: Optional[uuid.UUID] = None
    created_at: datetime


class ExportRequestRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    format: str
    requested_at: datetime
    expires_at: Optional[datetime] = None
    status: str
    download_url: Optional[str] = None
    failure_reason: Optional[str] = None
