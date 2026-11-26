"""Unified 300-DPI academic plotting defaults and Okabe-Ito palette for contest scripts."""

from __future__ import annotations

from pathlib import Path
import matplotlib as mpl
import matplotlib.figure

PALETTE: dict[str, str] = {
    "blue": "#0072B2",
    "vermilion": "#D55E00",
    "green": "#009E73",
    "orange": "#E69F00",
    "purple": "#CC79A7",
    "sky": "#56B4E9",
    "dark": "#222222",
    "gray": "#7F7F7F",
}
PALETTE_LIST: list[str] = list(PALETTE.values())


def apply_style(lang: str = "en", dpi: int = 300) -> None:
    """Configure publication-grade Matplotlib styling with colorblind-safe Okabe-Ito colors."""
    fonts = (
        ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
        if lang.lower().startswith("zh")
        else ["DejaVu Sans", "Arial", "Helvetica"]
    )
    mpl.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": dpi,
            "savefig.bbox": "tight",
            "font.family": "sans-serif",
            "font.sans-serif": fonts,
            "axes.unicode_minus": False,
            "axes.prop_cycle": mpl.cycler(color=PALETTE_LIST),
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.linestyle": "--",
            "grid.alpha": 0.35,
            "axes.labelsize": 10.5,
            "axes.titlesize": 11.5,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "legend.frameon": False,
            "legend.fontsize": 9.5,
            "lines.linewidth": 1.8,
        }
    )


def save_fig(
    fig: matplotlib.figure.Figure,
    stem_path: str | Path,
    dpi: int = 300,
) -> tuple[Path, Path]:
    """Save figure as both 300-DPI PNG and vector PDF under the given stem path."""
    stem = Path(stem_path)
    if stem.suffix.lower() in {".png", ".pdf"}:
        stem = stem.with_suffix("")
    stem.parent.mkdir(parents=True, exist_ok=True)
    png_path = stem.with_suffix(".png")
    pdf_path = stem.with_suffix(".pdf")
    fig.savefig(png_path, dpi=dpi, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    return png_path, pdf_path
