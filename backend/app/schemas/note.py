from datetime import datetime

from pydantic import BaseModel, Field


class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)
    tags: list[str] = Field(default_factory=list)
    category_id: str | None = None


class NoteUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = Field(default=None, min_length=1)
    tags: list[str] | None = None
    category_id: str | None = None


class NoteOut(BaseModel):
    id: str
    title: str
    content: str
    tags: list[str]
    category_id: str | None = None
    owner_id: str
    created_at: datetime
    updated_at: datetime
