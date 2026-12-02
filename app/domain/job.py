from enum import Enum
from datetime import datetime, timezone
from dataclasses import dataclass
from uuid import UUID, uuid4
# these need to point to each other 
class DocStatus(Enum):
    QUEUED="queued"
    RUNNING="running"
    SUCCEEDED="succeeded"
    FAILED="failed"

class InvalidTransition(Exception):
    pass

ALLOWED= {
    DocStatus.QUEUED: {DocStatus.RUNNING},
    DocStatus.RUNNING: {DocStatus.SUCCEEDED,DocStatus.FAILED},
    DocStatus.FAILED: {DocStatus.QUEUED},
    DocStatus.SUCCEEDED: set(),
}

@dataclass
class Document:
    id: UUID
    request: str
    response: str | None=None
    attempt: int = 0
    status: DocStatus=DocStatus.QUEUED
    token_count: int
    error: Exception
    #ok helper function checks whether state transitions are legal
    def _change_to(self,new_state):
        if new_state not in ALLOWED[self.status]:
            raise InvalidTransition(f"{self.status.value} -> {new_state} is not allowed")
        self.status=new_state
    def start(self):
        self._change_to(DocStatus.RUNNING)
        self.attempt+=1

    def retry(self):
        self._change_to(DocStatus.QUEUED)

    def failed(self):
        self._change_to(DocStatus.FAILED)

    def succeeded(self,result):
        self.response=result
        self._change_to(DocStatus.SUCCEEDED)





    # image: None
    # file_type: None

# @dataclass
# class Job:
#     id: UUID
#     tenant_id: UUID
#     idempotency_key: UUID #how is this made?
#     documents: list[Document]
#     instructions: str | None=None
#     status: JobStatus = JobStatus.QUEUED
#     attempt: int
#     results: list
#     error: int | None= None
#     created_at: datetime
#     updated_at: datetime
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

