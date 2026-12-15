from enum import Enum
from datetime import datetime, timezone
from dataclasses import dataclass, field
from uuid import UUID, uuid4
from typing import Any

# these need to point to each other 
class DocStatus(Enum):
    QUEUED="queued"
    RUNNING="running"
    SUCCEEDED="succeeded"
    FAILED="failed"

class InvalidTransition(Exception):
    def __init__(self, current: DocStatus, new: DocStatus) -> None:
        super().__init__(f"{current.value} -> {new.value} is not allowed")
        self.current = current
        self.new = new

ALLOWED: dict[DocStatus, set[DocStatus]] = {
    DocStatus.QUEUED: {DocStatus.RUNNING},
    DocStatus.RUNNING: {DocStatus.SUCCEEDED, DocStatus.FAILED, DocStatus.QUEUED},
    DocStatus.SUCCEEDED: set(),
    DocStatus.FAILED: set(),
}
#need this to have the code retry itself
RETRYABLE_CODES = frozenset({408, 429, 500, 502, 503, 504})
# I need to start making recurring functions like this 
def _now() -> datetime:
    return datetime.now(timezone.utc)

@dataclass
class DocError:
    code: int                 # 404, 429, 503...
    message: str
    retryable: bool

    @classmethod
    def from_code(cls, code: int, message: str)-> "DocError":
        return cls(code=code,message=message,retryable=code in RETRYABLE_CODES)
@dataclass
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0

    def add(self,other: "Usage")->None:
        self.input_tokens += other.input_tokens
        self.output_tokens += other.output_tokens

@dataclass
class Document:
    doc_id: str #not uuid since the client wants to know the name most likely
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)
    attempts: int = 0
    status: DocStatus=DocStatus.QUEUED
    output: str | None = None
    error: DocError | None = None
    usage: Usage = field(default_factory=Usage)
    updated_at: datetime = field(default_factory=_now)
    #ok helper function checks whether state transitions are legal
    def _change_to(self,new_state):
        if new_state not in ALLOWED[self.status]:
            raise InvalidTransition(self.status,new_state)
        self.status=new_state
        self.updated_at=_now()
    def start(self):
        self._change_to(DocStatus.RUNNING)
        self.attempts+=1
    def succeed(self,output:str, usage: Usage)-> None:
        self._change_to(DocStatus.SUCCEEDED)
        self.output=output
        self.error=None
        self.usage.add(usage)
    def retry(self):
            self._change_to(DocStatus.QUEUED)
    
    def fail(self,error: DocError):
        self._change_to(DocStatus.FAILED)
        self.error=error
    


    def handle_error(self, error: DocError, max_attempts: int, usage: Usage| None=None):
        if error.retryable and self.attempts<max_attempts:
            self.retry()
            self.error=error
        else:
            self.fail(error)
        if usage is not None:
            self.usage.add(usage)
        

