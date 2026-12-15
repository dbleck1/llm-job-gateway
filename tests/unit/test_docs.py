import pytest

from app.domain.docs import (
    ALLOWED, DocError, DocStatus, Document, InvalidTransition, Usage,
)

ALL = list(DocStatus)
ALLOWED_PAIRS = [(a, b) for a in ALL for b in ALLOWED[a]]
DISALLOWED_PAIRS = [(a, b) for a in ALL for b in ALL if b not in ALLOWED[a]]


def make_doc(status: DocStatus = DocStatus.QUEUED) -> Document:
    doc = Document(doc_id="contract-17.pdf", content="hello")
    doc.status = status  # set directly to test one transition in isolation
    return doc


@pytest.mark.parametrize("current,new", ALLOWED_PAIRS)
def test_allowed_transitions(current, new):
    doc = make_doc(current)
    doc._change_to(new)
    assert doc.status == new


@pytest.mark.parametrize("current,new", DISALLOWED_PAIRS)
def test_disallowed_transitions(current, new):
    doc = make_doc(current)
    with pytest.raises(InvalidTransition):
        doc._change_to(new)


def test_retryable_error_retries_until_max_then_fails():
    doc = make_doc()
    err = DocError.from_code(503, "unavailable")
    for expected in (DocStatus.QUEUED, DocStatus.QUEUED, DocStatus.FAILED):
        doc.start()
        doc.handle_error(err, max_attempts=3)
        assert doc.status == expected
    assert doc.attempts == 3


def test_non_retryable_error_fails_immediately():
    doc = make_doc()
    doc.start()
    doc.handle_error(DocError.from_code(404, "not found"), max_attempts=3)
    assert doc.status == DocStatus.FAILED
    assert doc.attempts == 1


def test_usage_adds_up_across_attempts():
    doc = make_doc()
    doc.start()
    doc.handle_error(DocError.from_code(503, "x"), 3, Usage(100, 0))
    doc.start()
    doc.succeed("summary", Usage(100, 50))
    assert doc.usage == Usage(200, 50)
    assert doc.error is None