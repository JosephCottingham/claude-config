"""The figure style for build/figures.py scripts: the dataviz reference palette, print-ready.

Slots 1 to 3 validate on all pairs (light surface); a fourth series needs secondary encoding.
Gray is for a reference series (a baseline), never for a category. Text uses the ink colors.

    from doclib.style import BLUE, GRAY, apply, figure_dir, save
    apply()
    fig, ax = plt.subplots(figsize=(3.4, 2.4))
    save(fig, figure_dir(__file__) / "results")
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e1"
BLUE, ORANGE, AQUA, GRAY = "#2a78d6", "#eb6834", "#1baf7a", "#8a8984"
SERIES = (BLUE, ORANGE, AQUA)
MARK = {"markersize": 5, "markeredgecolor": SURFACE, "markeredgewidth": 1.0}
RC = {
    "font.size": 8,
    "font.family": "DejaVu Sans",
    "axes.edgecolor": GRID,
    "axes.labelcolor": INK2,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "axes.facecolor": SURFACE,
    "figure.facecolor": SURFACE,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "grid.linestyle": "-",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.frameon": False,
    "lines.linewidth": 1.5,
    "lines.solid_capstyle": "round",
    "lines.solid_joinstyle": "round",
}


def apply() -> None:
    plt.rcParams.update(RC)


def figure_dir(script: str) -> Path:
    """The figures folder of the asset owner of a script in <owner>/build/.

    For a source directory that is <source dir>/assets/figures. The repo library docs/assets/
    has the same layout as a document's assets/ folder, so there it is docs/assets/figures.
    """
    owner = Path(script).resolve().parents[1]
    path = (owner if owner.name == "assets" else owner / "assets") / "figures"
    path.mkdir(parents=True, exist_ok=True)
    return path


def save(fig: Figure, stem: Path, dpi: int = 300) -> None:
    """Write <stem>.pdf for print and <stem>.png for slides, Markdown, and DOCX."""
    stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        stem.with_suffix(".pdf"),
        bbox_inches="tight",
        metadata={"CreationDate": None, "ModDate": None},
    )
    fig.savefig(stem.with_suffix(".png"), dpi=dpi, bbox_inches="tight")
    plt.close(fig)
