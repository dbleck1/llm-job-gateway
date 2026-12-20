from uuid import UUID

from app.domain.job import Job


class InMemoryJobRepository:

    def __init__(self) -> None:
        # use two dicts for this to act as a database
        self._jobs: dict[UUID, Job] = {}
        self._by_key: dict[tuple[UUID, str], UUID] = {}

    def add(self, job: Job) -> None:
        self._jobs[job.id] = job
        self._by_key[(job.tenant_id, job.idempotency_key)] = job.id

    def get(self, job_id: UUID) -> Job | None:
        return self._jobs.get(job_id)

    def get_by_idempotency_key(self, tenant_id: UUID, key: str) -> Job | None:
        job_id = self._by_key.get((tenant_id, key))
        if job_id is None:
            return None
        return self._jobs[job_id]
