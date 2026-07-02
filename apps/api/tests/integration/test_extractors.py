from pathlib import Path

import fitz
import openpyxl
from bs4 import BeautifulSoup  # noqa: F401 - confirms bs4 import path used by HtmlExtractor
from docx import Document as open_docx
from fastapi.testclient import TestClient
from pptx import Presentation

from app.main import app

client = TestClient(app)


def _upload_and_process(path: Path, mime: str) -> dict:
    with path.open("rb") as fh:
        upload = client.post("/api/documents", files={"file": (path.name, fh, mime)})
    assert upload.status_code == 200, upload.text
    document = upload.json()["document"]

    result = client.post(f"/api/documents/{document['id']}/process", json={"mode": "safe"})
    assert result.status_code == 200, result.text
    return {"document": document, "result": result.json()}


def test_pdf_extraction_end_to_end(tmp_path: Path) -> None:
    path = tmp_path / "sample.pdf"
    doc = fitz.open()
    page1 = doc.new_page()
    page1.insert_text((72, 72), "Big Heading", fontsize=24)
    page1.insert_text((72, 110), "First body paragraph line.", fontsize=11)
    page1.insert_text((72, 130), "Second body paragraph line.", fontsize=11)
    page1.insert_text((72, 150), "Third body paragraph line.", fontsize=11)
    page2 = doc.new_page()
    page2.insert_text((72, 72), "Page two paragraph.", fontsize=11)
    doc.save(str(path))
    doc.close()

    outcome = _upload_and_process(path, "application/pdf")
    assert outcome["document"]["pages"] == 2

    markdown = outcome["result"]["markdown"]
    assert "# Big Heading" in markdown
    assert "First body paragraph line." in markdown
    assert "Page two paragraph." in markdown


def test_docx_extraction_end_to_end(tmp_path: Path) -> None:
    path = tmp_path / "sample.docx"
    document = open_docx()
    document.add_heading("Report Title", level=1)
    document.add_paragraph("Intro paragraph.")
    table = document.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "A"
    table.cell(0, 1).text = "B"
    table.cell(1, 0).text = "1"
    table.cell(1, 1).text = "2"
    document.add_paragraph("Outro paragraph.")
    document.save(str(path))

    outcome = _upload_and_process(
        path, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    markdown = outcome["result"]["markdown"]
    assert "# Report Title" in markdown
    assert "Intro paragraph." in markdown
    assert "| A | B |" in markdown
    assert "Outro paragraph." in markdown


def test_xlsx_extraction_end_to_end(tmp_path: Path) -> None:
    path = tmp_path / "sample.xlsx"
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Sheet1"
    sheet.append(["Name", "Score"])
    sheet.append(["Alice", 90])
    sheet.append(["Bob", 85])
    workbook.save(str(path))

    outcome = _upload_and_process(
        path, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    assert outcome["document"]["pages"] == 1

    markdown = outcome["result"]["markdown"]
    assert "## Sheet1" in markdown
    assert "| Name | Score |" in markdown
    assert "Alice" in markdown
    assert "90" in markdown


def test_pptx_extraction_end_to_end(tmp_path: Path) -> None:
    path = tmp_path / "sample.pptx"
    presentation = Presentation()
    slide = presentation.slides.add_slide(presentation.slide_layouts[1])
    slide.shapes.title.text = "Slide Title"
    slide.placeholders[1].text_frame.text = "Bullet point content"
    presentation.save(str(path))

    outcome = _upload_and_process(
        path, "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    )
    assert outcome["document"]["pages"] == 1

    markdown = outcome["result"]["markdown"]
    assert "## Slide 1" in markdown
    assert "### Slide Title" in markdown
    assert "Bullet point content" in markdown


def test_html_extraction_end_to_end(tmp_path: Path) -> None:
    path = tmp_path / "sample.html"
    path.write_text(
        """
        <html><body>
        <div>
        <h1>Main Title</h1>
        <p>Intro paragraph.</p>
        <ul><li>Item one</li><li>Item two</li></ul>
        <table><tr><th>Col1</th><th>Col2</th></tr><tr><td>A</td><td>B</td></tr></table>
        <blockquote>Quoted text.</blockquote>
        <pre>code line</pre>
        </div>
        </body></html>
        """,
        encoding="utf-8",
    )

    outcome = _upload_and_process(path, "text/html")
    markdown = outcome["result"]["markdown"]
    assert "# Main Title" in markdown
    assert "Intro paragraph." in markdown
    assert "- Item one" in markdown
    assert "- Item two" in markdown
    assert "| Col1 | Col2 |" in markdown
    assert "> Quoted text." in markdown
    assert "code line" in markdown
