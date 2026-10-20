"""The figures of this document, written to assets/figures/ as PDF and PNG.

Needs matplotlib in the repo environment. Enable the step in doc.yaml when you add a figure.
"""

import matplotlib.pyplot as plt

from doclib.style import BLUE, GRAY, MARK, apply, figure_dir, save

apply()
fig, ax = plt.subplots(figsize=(3.4, 2.3))
ax.plot([1, 2, 3], [0.60, 0.68, 0.75], color=BLUE, marker="o", label="Method", **MARK)
ax.plot([1, 2, 3], [0.58, 0.62, 0.66], color=GRAY, marker="s", label="Baseline", **MARK)
ax.set_xlabel("Step")
ax.set_ylabel("Score")
ax.legend(loc="lower right", fontsize=6.5)
save(fig, figure_dir(__file__) / "example")
