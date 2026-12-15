from enum import Enum
from datetime import datetime, timezone
from dataclasses import dataclass, field
from uuid import UUID, uuid4
from typing import Any
from app.domain.docs import DocError, DocStatus, Document, InvalidTransition, Usage
@dataclass
class JobError:
    code: int                 # 404, 429, 503...
    message: str
    retryable: bool



class JobStatus(Enum):
    QUEUED="queued"
    RUNNING="running"
    SUCCEEDED="succeeded"
    FAILED="failed"
    PARTIAL="partial"

FINAL_STATUSES = frozenset({JobStatus.SUCCEEDED,JobStatus.FAILED,JobStatus.PARTIAL})
IN_PROGRESS= frozenset({DocStatus.QUEUED,DocStatus.RUNNING})

#another now
def _now()-> datetime:
    return datetime.now(timezone.utc)

@dataclass
class Job:
    tenant_id: UUID
    documents: list[Document]
    instructions: str
    id: UUID = field(default_factory=uuid4)

    # status: JobStatus = JobStatus.QUEUED
    idempotency_key: str | None = None #how is this made?
    error: DocError | None=None
    created_at: datetime = field(default_factory=_now)

    def __post_init__(self) -> None:
        if not self.documents:
            raise ValueError("a job needs at least one document")
        ids = [d.doc_id for d in self.documents]
        if len(ids) != len(set(ids)):
            raise ValueError("doc_id values must be unique within a job")
        
    @property
    def status(self) -> JobStatus:
        """Worked out from the documents, never stored."""
        if self.error is not None:
            return JobStatus.FAILED

        statuses = {d.status for d in self.documents}

        if statuses & IN_PROGRESS:
            #do not completely understand the & operator
            #& vs and
            nothing_started = statuses == {DocStatus.QUEUED} and all(d.attempts == 0 for d in self.documents)
            if nothing_started:
                return JobStatus.QUEUED
            else:
                return JobStatus.RUNNING
        if statuses == {DocStatus.SUCCEEDED}:
            #also look here for checking a dict
            return JobStatus.SUCCEEDED
        if statuses == {DocStatus.FAILED}:
            return JobStatus.FAILED
        return JobStatus.PARTIAL
            # so if all documents have the status queued and all documents have 0 attempts 
    @property
    def is_finished(self)-> bool:
        #pretty straight foreward just is it a final status or not
        return self.status in FINAL_STATUSES
    @property
    def usage(self) -> Usage:
        total = Usage()
        for d in self.documents:
            total.add(d.usage)
            #will automatically fill parameters here
        return total
    @property 
    def updated_at(self) -> datetime:
        #ok what is the * doing
        return max([self.created_at, *(d.updated_at for d in self.documents)])
    def document(self, doc_id: str) -> Document:
        for d in self.documents:
            if d.doc_id == doc_id:
                return d
        # key does not exist type shit
        raise KeyError(doc_id)
    def queued_documents(self)-> list[Document]:
        """What the dispatcher can pick from. Empty once the job is finished."""
        if self.is_finished:
            return []
        return [d for d in self.documents if d.status == DocStatus.QUEUED]
    def fail(self, error: DocError) -> None:
        """Fail the whole job (e.g. cancelled or rejected), not one document."""
        if self.is_finished:
            raise InvalidTransition(self.status, JobStatus.FAILED)
        self.error = error

    # @classmethod
    # def cls(self,
    #         tenant_id: UUID,
    #         idempotency_key: UUID,

    #         )

    # @property
    # def start():
    #     pass

    # def succeed(result):
    #     pass
    # def fail(error):
    #     pass
    # def retry():
    #     pass

