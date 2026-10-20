"""Page and slide images for a visual review: .cache/qa/<target>/<output>-NN.png.

PDF pages render with pdftoppm. PPTX and DOCX files convert to PDF with headless LibreOffice
first, so the images show the layout that PowerPoint and Word users see.
"""

import shutil
import subprocess
import tempfile
from pathlib import Path

from doclib.paths import tool


def to_pdf(path: Path, work: Path) -> Path:
    """Convert with a private LibreOffice profile: another running instance holds the shared
    profile lock, and a conversion that waits for it never finishes."""
    if path.suffix == ".pdf":
        return path
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(
            [
                tool("soffice"),
                f"-env:UserInstallation={Path(profile).as_uri()}",
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                str(work),
                str(path),
            ],
            check=True,
            capture_output=True,
        )
    return work / f"{path.stem}.pdf"


def render_pages(outputs: list[Path], qa_dir: Path, dpi: int = 60) -> list[Path]:
    if qa_dir.exists():
        shutil.rmtree(qa_dir)
    qa_dir.mkdir(parents=True)
    images = []
    for path in outputs:
        if path.suffix not in {".pdf", ".pptx", ".docx"}:
            continue
        pdf = to_pdf(path, qa_dir)
        prefix = qa_dir / f"{path.stem}-{path.suffix[1:]}"
        subprocess.run(
            [tool("pdftoppm"), "-r", str(dpi), "-png", str(pdf), str(prefix)], check=True
        )
        images += sorted(qa_dir.glob(f"{prefix.name}-*.png"))
    return images
