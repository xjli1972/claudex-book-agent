"""Shared chart style for the book (light theme, validated dataviz reference palette).

Usage in a chart script (charts/chNN-slug.py), run from the project root:
    import sys; sys.path.insert(0, "assets")
    import chartkit as ck
    fig, ax = ck.figure()                 # 7.2 x 4.2 in by default
    ax.plot(x, y, color=ck.SERIES[0], lw=ck.LINE)
    ck.label_end(ax, x[-1], y[-1], "pass@k", ck.SERIES[0])   # direct label
    ck.finish(fig, ax, "chNN-slug", title="...", xlabel="...", ylabel="...")

Rules (from the dataviz method): categorical colors in fixed order SERIES[0], [1], [2]...
never cycled; one y-axis only; 2 px lines; markers >= 8 px; legend for 2+ series and direct
labels for 4 or fewer; text in ink colors, never in the series color; recessive grid.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
INK_3 = "#8a8984"
GRID = "#e6e5e1"
# Categorical slots, light mode, fixed order: blue, orange, aqua, yellow, magenta, green, violet, red.
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
# Sequential blue ramp (light to dark) for magnitude.
BLUE_RAMP = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#2a78d6", "#256abf", "#1c5cab", "#104281"]
LINE = 2.0
MARKER = 8

_FONT = None
for name in ("SF Pro Text", "SF Pro", "Helvetica Neue", "Arial"):
    if any(f.name == name for f in font_manager.fontManager.ttflist):
        _FONT = name
        break

plt.rcParams.update({
    "font.family": _FONT or "sans-serif",
    "font.size": 11,
    "axes.facecolor": SURFACE,
    "figure.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "axes.edgecolor": INK_3,
    "axes.linewidth": 0.8,
    "axes.labelcolor": INK_2,
    "axes.titlecolor": INK,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.titlepad": 22,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "xtick.color": INK_2,
    "ytick.color": INK_2,
    "legend.frameon": False,
    "legend.labelcolor": INK_2,
    "lines.linewidth": LINE,
    "lines.markersize": MARKER,
    "mathtext.fontset": "stix",
})

OUT = Path("charts/png")


def figure(w: float = 7.2, h: float = 4.2, **kw):
    fig, ax = plt.subplots(figsize=(w, h), **kw)
    return fig, ax


def label_end(ax, x, y, text, color, dx=6, dy=0, ha="left"):
    """Direct label at a line's end: a small colored dot plus ink-colored text."""
    ax.plot([x], [y], marker="o", ms=5, color=color, mec=SURFACE, mew=1.5, zorder=5)
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points",
                color=INK, fontsize=10, va="center", ha=ha)


def note(ax, x, y, text, dx=0, dy=0, ha="left"):
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points",
                color=INK_2, fontsize=9.5, va="center", ha=ha)


def finish(fig, ax, slug: str, title: str = "", xlabel: str = "", ylabel: str = "",
           subtitle: str = "", legend: bool = False):
    if title:
        ax.set_title(title)
    if subtitle:
        ax.text(0, 1.0, subtitle, transform=ax.transAxes, fontsize=10, color=INK_2,
                va="bottom", ha="left")
    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)
    if legend:
        ax.legend(loc="best")
    ax.set_axisbelow(True)
    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{slug}.png"
    fig.savefig(path, dpi=220)
    plt.close(fig)
    print("wrote", path)
    return path
