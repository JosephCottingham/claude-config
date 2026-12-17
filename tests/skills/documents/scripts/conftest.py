import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
SCRIPTS = ROOT / "skills/documents/scripts"
sys.path.insert(0, str(SCRIPTS))

HAS_TECTONIC = shutil.which("tectonic") is not None or (Path.home() / ".local/bin/tectonic").exists()
needs_tectonic = pytest.mark.skipif(not HAS_TECTONIC, reason="tectonic is not installed; see scripts/ec2-bootstrap.sh")

FACTS_SCRIPT = """
from doclib.facts import Facts, num

facts = Facts.for_script(__file__)
facts.put("score", num(0.7512), "results.json")
facts.doc("latency", "320 ms", "notes/adr.md", found="320ms")
facts.save()
"""

DOC_YAML = """
title: Sample document
authors: [Test Author]
date: 2026-10-20
uses:
  shared: docs/assets/figures/shared.png
steps:
  - python {doc}/build/facts.py
targets:
  report:
    engine: pandoc
    source: src/report.md
    outputs: [pdf, docx, md]
    style: writing-style
  paper:
    engine: latex
    source: src/paper/main.tex
    template: acl
    body_pages: {max: 2, end_marker: "References"}
    forbidden: ["secret-repo"]
  deck:
    engine: pptx
    source: src/deck.yaml
    template: aws-summit-speaker-template.pptx
  blog:
    engine: markdown
    source: src/blog.md
    style: writing-style
  linkedin:
    engine: text
    source: src/linkedin.md
    style: writing-style
    limits: {words: [10, 60]}
"""

REPORT = """---
title: Sample report
---

# Results

The score is {{fact:score}} at a latency of {{fact:latency}}.

![A plot.](assets/figures/plot.png){width=40%}

![A shared figure.](uses/shared.png){width=40%}
"""

PAPER = r"""\documentclass[11pt]{article}
\usepackage[review]{acl}
\usepackage{times}
\usepackage{graphicx}
\title{Sample paper}
\author{Anonymous}
\begin{document}
\maketitle
\section{Introduction}
The score is {{fact:score}} \citep{known2020}.
\begin{figure}[h]
\includegraphics[width=0.5\columnwidth]{assets/figures/plot.png}
\caption{A plot.}
\end{figure}
\bibliography{references}
\end{document}
"""

BIB = """@article{known2020, author = {A. Author}, title = {A title}, journal = {J}, year = {2020}}
"""

DECK = """slides:
  - layout: "1_Section divider"
    fill: {0: "Sample deck"}
  - layout: "Title and Bulleted Content"
    fill:
      0: "Results"
      12: ["Score {{fact:score}}", ["at {{fact:latency}}"], "One more point"]
    notes: "The score comes from results.json."
  - layout: "Title and image"
    fill: {0: "A plot", 12: {image: assets/figures/plot.png}}
  - layout: "Title only"
    fill: {0: "A table"}
    table: {columns: [Metric, Value], rows: [[Score, "{{fact:score}}"]]}
"""

BLOG = """# Sample post

The model reached a score of {{fact:score}}.

![A plot.](assets/figures/plot.png)
"""

LINKEDIN = """We cut the latency of our speech pipeline to {{fact:latency}}.

The score stayed at {{fact:score}}, so the change cost nothing in quality.
"""

SOURCES = """- file: screenshots/ui.png
  kind: screenshot
  source: http://localhost:3000, the main page
  captured: 2026-10-20
  tool: chrome-devtools MCP
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def image(path: Path, color: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (400, 240), color).save(path)


def make_sample(repo: Path) -> Path:
    doc = repo / "docs/documents/sample"
    write(doc / "doc.yaml", DOC_YAML)
    write(doc / "build/facts.py", FACTS_SCRIPT)
    write(doc / "src/report.md", REPORT)
    write(doc / "src/paper/main.tex", PAPER)
    write(doc / "src/references.bib", BIB)
    write(doc / "src/deck.yaml", DECK)
    write(doc / "src/blog.md", BLOG)
    write(doc / "src/linkedin.md", LINKEDIN)
    write(doc / "assets/SOURCES.yaml", SOURCES)
    image(doc / "assets/figures/plot.png", "#2a78d6")
    image(doc / "assets/screenshots/ui.png", "#eeeeee")
    image(repo / "docs/assets/figures/shared.png", "#eb6834")
    write(repo / "results.json", '{"score": 0.7512}\n')
    write(repo / "notes/adr.md", "The ASR lookahead gives 320ms.\n")
    return doc


def run_doc(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPTS / "doc.py"), *args], cwd=repo, capture_output=True, text=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    make_sample(tmp_path)
    return tmp_path


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A sample repo with all targets built once, shared by the read-only tests of a module."""
    if not HAS_TECTONIC:
        pytest.skip("tectonic is not installed; see scripts/ec2-bootstrap.sh")
    root = tmp_path_factory.mktemp("built")
    make_sample(root)
    result = run_doc(root, "build", "docs/documents/sample")
    assert result.returncode == 0, result.stdout + result.stderr
    return root
