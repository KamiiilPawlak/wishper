import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.recording import RecordingStatus


class RecordingCreate(BaseModel):
    filename: str


class RecordingStatusOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status: RecordingStatus
    error_message: str | None
    updated_at: datetime


class RecordingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    filename: str
    status: RecordingStatus
    error_message: str | None
    language: str | None
    duration_seconds: float | None
    transcript_text: str | None
    summary_text: str | None
    keywords: list[str] | None
    title: str | None
    description: str | None
    chapters: list[dict[str, object]] | None
    created_at: datetime
    updated_at: datetime
