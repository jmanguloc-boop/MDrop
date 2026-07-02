from fastapi import Request
from fastapi.responses import JSONResponse


class MDropError(Exception):
    """Base for typed domain exceptions -> mapped to consistent JSON errors."""

    code: str = "internal_error"
    status_code: int = 500

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class UnsupportedFormatError(MDropError):
    code = "unsupported_format"
    status_code = 415


class FileTooLargeError(MDropError):
    code = "file_too_large"
    status_code = 413


class DocumentNotFoundError(MDropError):
    code = "document_not_found"
    status_code = 404


class ModeNotImplementedError(MDropError):
    code = "mode_not_implemented"
    status_code = 501


class ExtractionError(MDropError):
    code = "extraction_failed"
    status_code = 422


async def mdrop_error_handler(request: Request, exc: MDropError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.code, "message": exc.message},
    )
