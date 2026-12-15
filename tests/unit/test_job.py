from uuid import uuid4

import pytest

from app.domain.docs import DocError, DocStatus, Document, InvalidTransition, Usage
from app.domain.job import Job, JobStatus

Q, R, S, F = DocStatus.QUEUED, DocStatus.RUNNING, DocStatus.SUCCEEDED, DocStatus.FAILED


def make_job(*statuses: DocStatus) -> Job:
    docs = [Document(doc_id=f"doc-{i}", content="x") for i in range(len(statuses))]
    for d, s in zip(docs, statuses):
        d.status = s
        if s != Q:
            d.attempts = 1
    return Job(tenant_id=uuid4(), instructions="summarize", documents=docs)


@pytest.mark.parametrize(
    "doc_statuses,expected",
    [
        ((Q, Q), JobStatus.QUEUED),
        ((R, Q), JobStatus.RUNNING),
        ((S, Q), JobStatus.RUNNING),
        ((S, S), JobStatus.SUCCEEDED),
        ((F, F), JobStatus.FAILED),
        ((S, F), JobStatus.PARTIAL),
    ],
)
def test_status_is_derived_from_documents(doc_statuses, expected):
    assert make_job(*doc_statuses).status == expected


def test_requeued_doc_counts_as_running_not_queued():
    job = make_job(Q)
    job.documents[0].attempts = 1          # it ran once and was retried
    assert job.status == JobStatus.RUNNING


def test_job_level_error_overrides_documents():
    job = make_job(S, Q)
    job.fail(DocError(code=499, message="cancelled", retryable=False))
    assert job.status == JobStatus.FAILED
    assert job.queued_documents() == []


def test_cannot_fail_a_finished_job():
    job = make_job(S)
    with pytest.raises(InvalidTransition):
        job.fail(DocError(code=499, message="cancelled", retryable=False))


def test_usage_totals_documents():
    job = make_job(Q, Q)
    job.documents[0].usage = Usage(100, 20)
    job.documents[1].usage = Usage(50, 10)
    assert job.usage == Usage(150, 30)


def test_two_jobs_never_share_an_id():
    assert make_job(Q).id != make_job(Q).id


@pytest.mark.parametrize("docs", [[], [Document("a", "x"), Document("a", "y")]])
def test_invalid_document_lists_are_rejected(docs):
    with pytest.raises(ValueError):
        Job(tenant_id=uuid4(), instructions="summarize", documents=docs)