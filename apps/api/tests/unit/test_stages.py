from app.domain.document_model import Block, DocumentMetaModel, IntermediateDocument
from app.services.optimization.stages.dedupe_running import DedupeRunningStage
from app.services.optimization.stages.formatting_noise import FormattingNoiseStage
from app.services.optimization.stages.whitespace import WhitespaceStage

_META = DocumentMetaModel(filename="t.txt", format="txt", pages=None, size_bytes=1)


def _doc(blocks: list[Block]) -> IntermediateDocument:
    return IntermediateDocument(blocks=blocks, source=_META)


def test_dedupe_running_drops_repeated_short_blocks() -> None:
    doc = _doc(
        [
            Block(type="paragraph", text="Company Confidential"),
            Block(type="paragraph", text="Real content one."),
            Block(type="paragraph", text="Company Confidential"),
            Block(type="paragraph", text="Real content two."),
            Block(type="paragraph", text="Company Confidential"),
        ]
    )
    result = DedupeRunningStage().apply(doc)
    texts = [b.text for b in result.blocks]
    assert texts.count("Company Confidential") == 1
    assert "Real content one." in texts
    assert "Real content two." in texts


def test_dedupe_running_keeps_infrequent_repeats() -> None:
    doc = _doc(
        [
            Block(type="paragraph", text="Note"),
            Block(type="paragraph", text="Note"),
        ]
    )
    result = DedupeRunningStage().apply(doc)
    assert [b.text for b in result.blocks].count("Note") == 2


def test_whitespace_collapses_blank_runs_and_trims() -> None:
    doc = _doc([Block(type="paragraph", text="  Hello \n\n\n\n world  ")])
    result = WhitespaceStage().apply(doc)
    assert result.blocks[0].text == "Hello\n\n world"


def test_whitespace_drops_empty_text_bearing_blocks() -> None:
    doc = _doc([Block(type="paragraph", text="   \n\n  ")])
    result = WhitespaceStage().apply(doc)
    assert result.blocks == []


def test_formatting_noise_drops_rule_blocks_and_decorative_lines() -> None:
    doc = _doc(
        [
            Block(type="rule"),
            Block(type="paragraph", text="---"),
            Block(type="paragraph", text="Real content.", meta={"style": "bold"}),
        ]
    )
    result = FormattingNoiseStage().apply(doc)
    assert len(result.blocks) == 1
    assert result.blocks[0].text == "Real content."
    assert result.blocks[0].meta == {}
