from app.core.errors import UnsupportedFormatError
from app.services.extraction.base import Extractor
from app.services.extraction.docx import DocxExtractor
from app.services.extraction.html import HtmlExtractor
from app.services.extraction.pdf import PdfExtractor
from app.services.extraction.pptx import PptxExtractor
from app.services.extraction.text import TextExtractor
from app.services.extraction.xlsx import XlsxExtractor

_REGISTRY: dict[str, Extractor] = {
    ".txt": TextExtractor(),
    ".md": TextExtractor(),
    ".pdf": PdfExtractor(),
    ".docx": DocxExtractor(),
    ".xlsx": XlsxExtractor(),
    ".pptx": PptxExtractor(),
    ".html": HtmlExtractor(),
    ".htm": HtmlExtractor(),
}


def get_extractor(extension: str) -> Extractor:
    try:
        return _REGISTRY[extension]
    except KeyError:
        raise UnsupportedFormatError(f"No extractor registered for '{extension}'") from None
