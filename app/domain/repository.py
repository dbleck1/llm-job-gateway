from app.domain.job import Job
from typing import Protocol
from uuid import UUID
class JobRepository(Protocol):
    def add(job: Job)->None:
        pass
    def get(job_id: UUID)->None:
        pass
    def get_by_idempotency_key(tenant_id: UUID,key: str)->Job:
        pass
