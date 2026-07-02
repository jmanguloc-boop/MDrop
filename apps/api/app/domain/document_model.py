from typing import Literal

from pydantic import BaseModel, Field

BlockType = Literal[
    "heading", "paragraph", "list", "table",
    "code", "image", "quote", "rule", "pagebreak",
]


class Block(BaseModel):
    type: BlockType
    text: str | None = None
    level: int | None = None
    rows: list[list[str]] | None = None
    meta: dict = Field(default_factory=dict)


class DocumentMetaModel(BaseModel):
    filename: str
    format: str
    pages: int | None = None
    size_bytes: int


class IntermediateDocument(BaseModel):
    blocks: list[Block]
    source: DocumentMetaModel
