from datetime import datetime
from typing import TypeAlias

from pydantic import BaseModel, ConfigDict, Field, field_validator

TITLE_MAX_LENGTH = 200
DESCRIPTION_MAX_LENGTH = 2000


def _strip_string(value: object) -> object:
    if isinstance(value, str):
        return value.strip()
    return value


def _reject_null(value: object, field_name: str) -> object:
    if value is None:
        raise ValueError(f"{field_name} must not be null")
    return value


def _empty_to_none(value: str | None) -> str | None:
    if value == "":
        return None
    return value


class TaskCreate(BaseModel):
    """Payload for creating a task."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(..., min_length=1, max_length=TITLE_MAX_LENGTH)
    description: str | None = Field(default=None, max_length=DESCRIPTION_MAX_LENGTH)
    completed: bool = False

    @field_validator("title", "description", mode="before")
    @classmethod
    def strip_text_fields(cls, value: object) -> object:
        return _strip_string(value)

    @field_validator("description")
    @classmethod
    def normalize_description(cls, value: str | None) -> str | None:
        return _empty_to_none(value)


class TaskUpdate(BaseModel):
    """Payload for partially updating a task."""

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=TITLE_MAX_LENGTH)
    description: str | None = Field(default=None, max_length=DESCRIPTION_MAX_LENGTH)
    completed: bool | None = None

    @field_validator("title", "description", mode="before")
    @classmethod
    def strip_text_fields(cls, value: object) -> object:
        return _strip_string(value)

    @field_validator("title", mode="before")
    @classmethod
    def reject_null_title(cls, value: object) -> object:
        return _reject_null(value, "title")

    @field_validator("completed", mode="before")
    @classmethod
    def reject_null_completed(cls, value: object) -> object:
        return _reject_null(value, "completed")

    @field_validator("description")
    @classmethod
    def normalize_description(cls, value: str | None) -> str | None:
        return _empty_to_none(value)


class Task(BaseModel):
    """Stored task returned by the API."""

    id: int
    title: str = Field(..., min_length=1, max_length=TITLE_MAX_LENGTH)
    description: str | None = Field(default=None, max_length=DESCRIPTION_MAX_LENGTH)
    completed: bool
    created_at: datetime
    updated_at: datetime


CompletedFilter: TypeAlias = bool | None
