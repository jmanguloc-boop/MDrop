from abc import ABC, abstractmethod

from app.domain.document_model import IntermediateDocument


class Stage(ABC):
    """A stage's only job: IntermediateDocument -> IntermediateDocument."""

    name: str

    @abstractmethod
    def apply(self, document: IntermediateDocument) -> IntermediateDocument: ...
