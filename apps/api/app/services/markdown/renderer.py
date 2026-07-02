from app.domain.document_model import IntermediateDocument


def render_markdown(document: IntermediateDocument) -> str:
    lines: list[str] = []
    for block in document.blocks:
        if block.type == "heading":
            level = min(block.level or 1, 6)
            lines.append(f"{'#' * level} {block.text or ''}".rstrip())
        elif block.type == "paragraph":
            lines.append(block.text or "")
        elif block.type == "quote":
            lines.append("\n".join(f"> {line}" for line in (block.text or "").splitlines()))
        elif block.type == "code":
            lines.append(f"```\n{block.text or ''}\n```")
        elif block.type == "list":
            items = [item for item in (block.text or "").splitlines() if item]
            lines.append("\n".join(f"- {item}" for item in items))
        elif block.type == "table" and block.rows:
            lines.append(_render_table(block.rows))
        elif block.type == "rule":
            lines.append("---")
        # "image" and "pagebreak" carry no text-renderable content in the MVP
    return ("\n\n".join(line for line in lines if line) + "\n") if lines else ""


def _render_table(rows: list[list[str]]) -> str:
    if not rows:
        return ""
    header, *body = rows
    out = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join(["---"] * len(header)) + " |",
    ]
    out.extend("| " + " | ".join(row) + " |" for row in body)
    return "\n".join(out)
