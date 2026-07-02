"""Upload / process / events / result. Events (SSE) is stubbed pending the
next milestone; upload, process, and result are fully implemented.
"""
import uuid

from fastapi import APIRouter, File, UploadFile

from app.api.deps import JobStoreDep, SettingsDep
from app.core.errors import DocumentNotFoundError, ExtractionError, MDropError
from app.schemas.document import DocumentMeta, UploadResponse
from app.schemas.metrics import CostEstimate, ProcessResult, TokenMetrics
from app.schemas.optimization import ProcessRequest
from app.services.extraction.registry import get_extractor
from app.services.markdown.renderer import render_markdown
from app.services.optimization.modes import build_stages
from app.services.optimization.pipeline import OptimizationPipeline
from app.services.tokenization.base import get_tokenizer
from app.services.tokenization.pricing import estimate_cost
from app.utils.files import temp_workspace, validate_upload

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=UploadResponse)
async def upload_document(
    settings: SettingsDep,
    jobs: JobStoreDep,
    file: UploadFile = File(...),
) -> UploadResponse:
    filename = file.filename or "upload"
    content = await file.read()
    ext = validate_upload(filename, len(content), settings)

    extractor = get_extractor(ext)
    try:
        with temp_workspace(ext, content) as path:
            document = extractor.extract(path, filename)
    except MDropError:
        raise
    except Exception as exc:
        raise ExtractionError(f"Failed to parse '{filename}': {exc}") from exc

    tokenizer = get_tokenizer("gpt")
    full_text = "\n\n".join(b.text for b in document.blocks if b.text)
    estimated_tokens = tokenizer.count(full_text)

    meta = DocumentMeta(
        id=str(uuid.uuid4()),
        filename=filename,
        format=ext.lstrip("."),
        size_bytes=len(content),
        pages=document.source.pages,
        estimated_tokens=estimated_tokens,
    )
    jobs.create(document, meta)
    return UploadResponse(document=meta)


@router.post("/{document_id}/process", response_model=ProcessResult)
async def process_document(
    document_id: str,
    body: ProcessRequest,
    settings: SettingsDep,
    jobs: JobStoreDep,
) -> ProcessResult:
    job = jobs.get(document_id)
    if job is None:
        raise DocumentNotFoundError(f"No document '{document_id}'")

    stages = build_stages(body.mode, body.toggles)  # raises ModeNotImplementedError (501)
    jobs.start_processing(document_id)

    try:
        tokenizer = get_tokenizer(body.tokenizer)
        baseline_markdown = render_markdown(job.document)
        baseline_tokens = tokenizer.count(baseline_markdown)

        optimized_document = job.document
        pipeline = OptimizationPipeline(stages)
        for document_state, event in pipeline.run(job.document):
            optimized_document = document_state
            jobs.record_event(document_id, event)

        optimized_markdown = render_markdown(optimized_document)
        optimized_tokens = tokenizer.count(optimized_markdown)

        reduction_percent = (
            round((1 - optimized_tokens / baseline_tokens) * 100, 2)
            if baseline_tokens
            else 0.0
        )
        price_per_1k = settings.token_price_per_1k.get(body.tokenizer, 0.0)
        original_cost = estimate_cost(baseline_tokens, price_per_1k)
        optimized_cost = estimate_cost(optimized_tokens, price_per_1k)

        result = ProcessResult(
            markdown=optimized_markdown,
            metrics=TokenMetrics(
                original_tokens=baseline_tokens,
                optimized_tokens=optimized_tokens,
                reduction_percent=reduction_percent,
            ),
            cost=CostEstimate(
                original_cost=original_cost,
                optimized_cost=optimized_cost,
                saved=round(original_cost - optimized_cost, 6),
            ),
        )
    except MDropError:
        raise
    except Exception as exc:
        jobs.fail(document_id, str(exc))
        raise

    jobs.complete(document_id, result)
    return result


@router.get("/{document_id}/events", status_code=501)
async def stream_events(document_id: str) -> dict[str, str]:
    return {"code": "not_implemented", "message": "SSE event streaming lands in the next milestone."}


@router.get("/{document_id}/result")
async def get_result(document_id: str, jobs: JobStoreDep) -> ProcessResult:
    job = jobs.get(document_id)
    if job is None or job.result is None:
        raise DocumentNotFoundError(f"No result for document '{document_id}'")
    return job.result
