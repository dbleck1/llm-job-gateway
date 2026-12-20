from app.domain.repository import JobRepository
from app.infra.memory_repo import InMemoryJobRepository

_repository = InMemoryJobRepository()  # created once, when the module is imported


def get_repository() -> JobRepository:
    return _repository