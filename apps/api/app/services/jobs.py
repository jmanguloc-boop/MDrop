"""In-memory job store (MVP). Redis/queue backend can drop in later without
touching routes — callers only depend on this interface.
"""
from dataclasses import dataclass, field
from enum import Enum

from app.core.errors import DocumentNotFoundError
from app.domain.document_model import IntermediateDocument
from app.schemas.document import DocumentMeta
from app.schemas.metrics import ProcessResult
from app.schemas.progress import StageEvent


class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    ERROR = "error"


@dataclass
class Job:
    id: str
    document: IntermediateDocument
    meta: DocumentMeta
    status: JobStatus = JobStatus.PENDING
    events: list[StageEvent] = field(default_factory=list)
    result: ProcessResult | None = None
    error: str | None = None


class JobStore:
    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}

    def create(self, document: IntermediateDocument, meta: DocumentMeta) -> Job:
        job = Job(id=meta.id, document=document, meta=meta)
        self._jobs[job.id] = job
        return job

    def get(self, job_id: str) -> Job | None:
        return self._jobs.get(job_id)

    def start_processing(self, job_id: str) -> Job:
        job = self._require(job_id)
        job.status = JobStatus.PROCESSING
        job.events = []
        job.result = None
        job.error = None
        return job

    def record_event(self, job_id: str, event: StageEvent) -> None:
        self._require(job_id).events.append(event)

    def complete(self, job_id: str, result: ProcessResult) -> Job:
        job = self._require(job_id)
        job.result = result
        job.status = JobStatus.DONE
        return job

    def fail(self, job_id: str, message: str) -> Job:
        job = self._require(job_id)
        job.status = JobStatus.ERROR
        job.error = message
        return job

    def _require(self, job_id: str) -> Job:
        job = self._jobs.get(job_id)
        if job is None:
            raise DocumentNotFoundError(f"No job '{job_id}'")
        return job
