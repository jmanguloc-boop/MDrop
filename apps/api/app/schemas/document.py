from pydantic import BaseModel


class DocumentMeta(BaseModel):
    id: str
    filename: str
    format: str
    size_bytes: int
    pages: int | None = None
    estimated_tokens: int


class UploadResponse(BaseModel):
    document: DocumentMeta
