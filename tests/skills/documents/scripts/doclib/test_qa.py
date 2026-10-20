import shutil
from pathlib import Path

import pytest

from doclib.qa import render_pages

DOC = "docs/documents/sample"


@pytest.mark.skipif(
    shutil.which("soffice") is None, reason="needs LibreOffice (scripts/ec2-bootstrap.sh)"
)
def test_pdf_docx_and_pptx_render_to_images(built: Path, tmp_path: Path) -> None:
    out = built / DOC / "out"
    images = render_pages(
        [out / "report.pdf", out / "report.docx", out / "deck.pptx", out / "linkedin.txt"],
        tmp_path / "qa",
    )
    names = {p.name for p in images}
    assert "report-pdf-1.png" in names
    assert "report-docx-1.png" in names
    assert {f"deck-pptx-{n}.png" for n in range(1, 5)} <= names
