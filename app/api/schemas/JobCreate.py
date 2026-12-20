from pydantic import BaseModel, Field, field_validator
from uuid import UUID
from datetime import datetime
from app.domain.job import JobStatus
class JobCreate(BaseModel):
    documents: list[list[str]]
    instructions: str
    tenanat_id: UUID

class JobOut(BaseModel):
    id: UUID
    status: JobStatus
    attempts: int
    result: str | None=None
    error: int | None=None
    created_at: datetime