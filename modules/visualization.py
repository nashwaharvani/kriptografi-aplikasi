"""Grafik Matplotlib bertema gelap."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BG, FG, GRID = "#0f1b3a", "#cbd5e1", "#24366b"
WARNA = ("#ef4444", "#22c55e", "#3b82f6")


def _gaya(ax, judul):
    ax.set_facecolor(BG)
    ax.set_title(judul, color="#e6edf7", fontsize=11, pad=8)
    ax.tick_params(colors=FG, labelsize=8)
    ax.grid(color=GRID, lw=0.6, alpha=0.7)
    for s in ax.spines.values():
        s.set_color(GRID)


def histogram_figure(images: dict):
    """Satu panel histogram per gambar (Grayscale: 1 kurva, RGB: 3 kurva)."""
    fig, axes = plt.subplots(1, len(images), figsize=(4.6 * len(images), 3.1), facecolor=BG)
    for ax, (nama, arr) in zip(np.atleast_1d(axes), images.items()):
        _gaya(ax, nama)
        if arr.ndim == 2:
            ax.fill_between(range(256), np.bincount(arr.ravel(), minlength=256), color="#22d3ee", alpha=0.7)
        else:
            for c, (w, lab) in enumerate(zip(WARNA, "RGB")):
                ax.plot(np.bincount(arr[..., c].ravel(), minlength=256), color=w, lw=1, label=lab)
            ax.legend(facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=7)
        ax.set_xlim(0, 255)
        ax.set_xlabel("Intensitas", color=FG, fontsize=8)
        ax.set_ylabel("Jumlah", color=FG, fontsize=8)
    fig.tight_layout()
    return fig


def bar_figure(labels, values, judul, ylabel, refs=None, ymax=None):
    """Diagram batang; refs = nilai acuan (garis putus-putus) per batang, opsional."""
    fig, ax = plt.subplots(figsize=(4.6, 3.1), facecolor=BG)
    _gaya(ax, judul)
    ax.bar(labels, values, color=["#22d3ee", "#8b5cf6", "#3b82f6"][: len(values)], width=0.55)
    for i, v in enumerate(values):
        ax.text(i, v, f"{v:.3f}", ha="center", va="bottom", color="#e6edf7", fontsize=8)
    if refs:
        for i, r in enumerate(refs):
            ax.hlines(r, i - 0.4, i + 0.4, colors="#f59e0b", linestyles="--", lw=1.5)
    ax.set_ylabel(ylabel, color=FG, fontsize=8)
    ax.set_ylim(0, ymax or max(list(values) + list(refs or [0])) * 1.18 + 1e-9)
    fig.tight_layout()
    return fig


def mini_hist(arr, judul):
    """Histogram kecil untuk dashboard satu layar."""
    fig, ax = plt.subplots(figsize=(3.4, 1.55), facecolor=BG, dpi=200)
    ax.set_facecolor(BG)
    ax.set_title(judul, color="#e6edf7", fontsize=7, pad=3)
    ax.tick_params(colors=FG, labelsize=5, length=2, pad=1)
    ax.grid(color=GRID, lw=0.4, alpha=0.7)
    for s in ax.spines.values():
        s.set_color(GRID)
    if arr.ndim == 2:
        ax.fill_between(range(256), np.bincount(arr.ravel(), minlength=256), color="#22d3ee", alpha=0.7)
    else:
        for c, w in enumerate(WARNA):
            ax.plot(np.bincount(arr[..., c].ravel(), minlength=256), color=w, lw=0.7)
    ax.set_xlim(0, 255)
    fig.subplots_adjust(left=0.1, right=0.99, top=0.85, bottom=0.15)
    return fig
