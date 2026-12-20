from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Response, status

from app.api.deps import get_repository
from app.api.schemas.JobCreate import JobCreate, JobOut
from app.domain.job import Document, Job
from app.domain.repository import JobRepository

router = APIRouter(prefix="/jobs", tags=["jobs"])

Repo = Annotated[JobRepository, Depends(get_repository)]


@router.post("", status_code=status.HTTP_202_ACCEPTED, response_model=JobOut)
def create_job(
    body: JobCreate,
    response: Response,
    repo: Repo,
    
    idempotency_key: Annotated[str, Header(min_length=1, max_length=255)],
) -> JobOut:
    job = repo.get_by_idempotency_key(body.tenant_id, idempotency_key)
    if job is None:
        job = Job(
            tenant_id=body.tenant_id,
            idempotency_key=idempotency_key,
            documents=[Document(name=d.name, content=d.content) for d in body.documents],
            instructions=body.instructions,
        )
        repo.add(job)

    response.headers["Location"] = f"/jobs/{job.id}"
    return JobOut.model_validate(job)


@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: UUID, repo: Repo) -> JobOut:
    job = repo.get(job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return JobOut.model_validate(job)
# from fastapi import APIRouter, Depends, HTTPException, status
# from app.api.schemas.JobCreate import JobCreate, JobOut
# from app.infra.memory_repo import JobMemoryRepo
# from app.domain.job import Job
# from app.domain.docs import Document
# from uuid import UUID
# router = APIRouter(prefix="/jobs", tags=["jobs"])
# # doc_id: str #not uuid since the client wants to know the name most likely
# #     content: str
# #     metadata: dict[str, Any] = field(default_factory=dict)
# #     attempts: int = 0
# #     status: DocStatus=DocStatus.QUEUED
# #     output: str | None = None
# #     error: DocError | None = None
# #     usage: Usage = field(default_factory=Usage)
# #     updated_at: datetime = field(default_factory=_now)
# @router.post("/")
# def add_job(
#     data: JobCreate,
#     idempotency_key: str | None=None,
#     job_repo = Depends(JobMemoryRepo)
#     ):
#     try:
#         documents = [Document(doc_id=doc[0],content=doc[1]) for doc in data.documents]
#         job = Job(
#             tenant_id=data.tenanat_id,
#             documents=documents,
#             instructions=data.instructions,
#             idempotency_key=idempotency_key
#         )

#         job_repo.add(job)
#         return job
#     except ValueError as e:
#         print("NOOOO")
#         raise HTTPException(
#             status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
#             detail=str(e),
#         )
    
# @router.get("/")
# def get_job_by_id(
#     job_id: UUID,
#     job_repo = Depends(JobMemoryRepo)
#     ):
#     try:
#         job=job_repo.get(job_id)
#         return job
#     except ValueError as e:
#             print("NOOOO")
#             raise HTTPException(
#                 status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
#                 detail=str(e),
#             )
        
# # @router.get("/")
