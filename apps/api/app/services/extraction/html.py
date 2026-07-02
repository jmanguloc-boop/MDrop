from pathlib import Path

from bs4 import BeautifulSoup, Tag

from app.domain.document_model import Block, DocumentMetaModel, IntermediateDocument
from app.services.extraction.base import Extractor

_HEADING_TAGS = {f"h{i}": i for i in range(1, 7)}


class HtmlExtractor(Extractor):
    """BeautifulSoup4: walks the body tree, turning block-level tags into
    Blocks and recursing through generic containers (div/section/etc).
    """

    def extract(self, path: Path, filename: str) -> IntermediateDocument:
        html = path.read_text(encoding="utf-8", errors="replace")
        soup = BeautifulSoup(html, "html.parser")
        body = soup.body or soup
        blocks = _walk(body)
        return IntermediateDocument(
            blocks=blocks,
            source=DocumentMetaModel(
                filename=filename,
                format=Path(filename).suffix.lstrip(".").lower() or "html",
                pages=None,
                size_bytes=path.stat().st_size,
            ),
        )


def _walk(node: Tag) -> list[Block]:
    blocks: list[Block] = []
    for child in node.find_all(recursive=False):
        blocks.extend(_convert(child))
    return blocks


def _convert(tag: Tag) -> list[Block]:
    name = tag.name.lower()

    if name in _HEADING_TAGS:
        text = tag.get_text(" ", strip=True)
        return [Block(type="heading", text=text, level=_HEADING_TAGS[name])] if text else []

    if name == "p":
        text = tag.get_text(" ", strip=True)
        return [Block(type="paragraph", text=text)] if text else []

    if name in ("ul", "ol"):
        items = [li.get_text(" ", strip=True) for li in tag.find_all("li", recursive=False)]
        items = [item for item in items if item]
        return [Block(type="list", text="\n".join(items))] if items else []

    if name == "table":
        rows = [
            [cell.get_text(" ", strip=True) for cell in row.find_all(["td", "th"], recursive=False)]
            for row in tag.find_all("tr", recursive=True)
        ]
        rows = [row for row in rows if row]
        return [Block(type="table", rows=rows)] if rows else []

    if name == "hr":
        return [Block(type="rule")]

    if name == "pre":
        text = tag.get_text(strip=False).strip("\n")
        return [Block(type="code", text=text)] if text else []

    if name == "blockquote":
        text = tag.get_text(" ", strip=True)
        return [Block(type="quote", text=text)] if text else []

    # Generic container (div/section/article/body/...): recurse into children
    return _walk(tag)
