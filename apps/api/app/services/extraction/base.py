from abc import ABC, abstractmethod
from pathlib import Path

from app.domain.document_model import IntermediateDocument


class Extractor(ABC):
    """Every format's only job: produce a faithful IntermediateDocument.
    Optimization and rendering never touch raw bytes, only this model.
    """

    @abstractmethod
    def extract(self, path: Path, filename: str) -> IntermediateDocument: ...
