from __future__ import annotations

from pathlib import Path
import textwrap

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)

STEM = "figure5A_reasoning_decision_map_draft"

BG = "#020303"
PANEL = "#061211"
PANEL_RED = "#160707"
PANEL_BLUE = "#07101b"
TEAL = "#008f8d"
TEAL_LIGHT = "#2ec7bd"
RED = "#ff1d1d"
BLUE = "#1942ff"
WHITE = "#f5f7f7"
MUTED = "#b9c3c2"
GRAY = "#202326"


def wrap(text: str, width: int) -> str:
    return "\n".join(textwrap.fill(line, width=width) for line in text.split("\n"))


def text(ax, x, y, s, *, size=11, color=WHITE, weight="bold", ha="left", va="top", linespacing=1.12):
    ax.text(
        x,
        y,
        s,
        transform=ax.transAxes,
        ha=ha,
        va=va,
        color=color,
        fontsize=size,
        fontweight=weight,
        family="Arial",
        linespacing=linespacing,
    )


def box(
    ax,
    x,
    y,
    w,
    h,
    *,
    edge=TEAL,
    face=PANEL,
    lw=2.3,
    radius=0.018,
    linestyle="-",
):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.010,rounding_size={radius}",
        transform=ax.transAxes,
        fc=face,
        ec=edge,
        lw=lw,
        linestyle=linestyle,
    )
    ax.add_patch(patch)
    return patch


def titled_box(
    ax,
    x,
    y,
    w,
    h,
    title,
    body,
    *,
    edge=TEAL,
    face=PANEL,
    title_color=TEAL_LIGHT,
    body_color=WHITE,
    title_size=12,
    body_size=10.5,
    width=30,
):
    box(ax, x, y, w, h, edge=edge, face=face)
    text(ax, x + 0.018, y + h - 0.030, title, size=title_size, color=title_color)
    text(
        ax,
        x + 0.018,
        y + h - 0.074,
        wrap(body, width),
        size=body_size,
        color=body_color,
        linespacing=1.18,
    )


def arrow(ax, start, end, *, color=BLUE, rad=0.0, lw=2.4, scale=16):
    arr = FancyArrowPatch(
        start,
        end,
        transform=ax.transAxes,
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>",
        mutation_scale=scale,
        lw=lw,
        color=color,
        shrinkA=8,
        shrinkB=8,
    )
    ax.add_patch(arr)


def chip(ax, x, y, label, *, edge, face="#061211", w=0.17):
    box(ax, x, y, w, 0.045, edge=edge, face=face, lw=1.9, radius=0.017)
    text(ax, x + w / 2, y + 0.023, label, size=10.5, color=edge, ha="center", va="center")


def pathway(ax, y, label, observation, diagnosis, condition, result, *, accent, panel, scope):
    # Row label.
    box(ax, 0.055, y + 0.040, 0.095, 0.145, edge=accent, face="#050808", lw=2.2)
    text(ax, 0.1025, y + 0.138, label, size=14, color=accent, ha="center", va="center")
    text(ax, 0.1025, y + 0.082, scope, size=9.5, color=MUTED, ha="center", va="center")

    titled_box(
        ax,
        0.175,
        y,
        0.195,
        0.225,
        "Condition 1 observation",
        observation,
        edge=accent,
        face=panel,
        title_color=accent,
        body_size=10.2,
        width=23,
    )
    titled_box(
        ax,
        0.420,
        y,
        0.235,
        0.225,
        "Reasoning diagnosis",
        diagnosis,
        edge=BLUE,
        face=PANEL_BLUE,
        title_color=WHITE,
        body_size=10.2,
        width=29,
    )
    titled_box(
        ax,
        0.705,
        y,
        0.220,
        0.225,
        condition,
        result,
        edge=accent,
        face=panel,
        title_color=accent,
        body_size=10.6,
        width=25,
    )
    arrow(ax, (0.370, y + 0.113), (0.420, y + 0.113), color=BLUE)
    arrow(ax, (0.655, y + 0.113), (0.705, y + 0.113), color=BLUE)


def main() -> None:
    fig, ax = plt.subplots(figsize=(15.2, 8.0), dpi=300)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    text(ax, 0.035, 0.960, "A", size=25, color=RED)
    text(
        ax,
        0.085,
        0.955,
        "Reasoning-guided adaptation to distinct amine classes",
        size=15.5,
        color=TEAL_LIGHT,
    )

    chip(ax, 0.085, 0.830, "experimental feedback", edge=RED, w=0.178)
    chip(ax, 0.285, 0.830, "literature priors", edge=TEAL_LIGHT, w=0.155)
    chip(ax, 0.462, 0.830, "LLM reasoning", edge=BLUE, face=PANEL_BLUE, w=0.145)
    chip(ax, 0.629, 0.830, "condition redesign", edge=TEAL_LIGHT, w=0.175)
    arrow(ax, (0.263, 0.852), (0.285, 0.852), color=MUTED, lw=1.8, scale=12)
    arrow(ax, (0.440, 0.852), (0.462, 0.852), color=MUTED, lw=1.8, scale=12)
    arrow(ax, (0.607, 0.852), (0.629, 0.852), color=MUTED, lw=1.8, scale=12)

    # Column captions.
    text(ax, 0.175, 0.765, "Failure under Condition 1", size=11.0, color=MUTED)
    text(ax, 0.420, 0.765, "Mechanistic readout", size=11.0, color=MUTED)
    text(ax, 0.705, 0.765, "Validated manifold", size=11.0, color=MUTED)

    pathway(
        ax,
        0.500,
        "Aniline",
        "Product not detected / trace.\nAromatic amine no longer follows the aliphatic-amine trend.",
        "No alpha-C-H handle for amine-driven reductive initiation.\nNi source and ligand-like base become decisive.",
        "Condition 2",
        "Quinuclidine + Ni(acac)2.\nAniline product: 97% under N2.\nCorresponding scope: panel B.",
        accent=RED,
        panel=PANEL_RED,
        scope="aromatic",
    )

    pathway(
        ax,
        0.220,
        "Indoline",
        "Ca. 1% yield and blue reaction mixture.\nThe color flags a different Ni-amine environment.",
        "Alpha-C-H remains available, but base/speciation is mismatched.\nA soluble organic base can redirect the manifold.",
        "Condition 3",
        "DABCO-based conditions.\nIndoline product: 93-94%.\nCorresponding scope: panel C.",
        accent=TEAL_LIGHT,
        panel=PANEL,
        scope="heterocyclic",
    )

    box(ax, 0.055, 0.070, 0.870, 0.095, edge=TEAL, face=GRAY, lw=2.0, linestyle="--")
    text(
        ax,
        0.490,
        0.118,
        "Figure 5A message: the failed substrates are diagnostic experiments; reasoning converts them into condition-specific expansion routes.",
        size=12.2,
        color=WHITE,
        ha="center",
        va="center",
    )

    for suffix in ["png", "svg", "pdf"]:
        fig.savefig(OUT / f"{STEM}.{suffix}", facecolor=fig.get_facecolor(), pad_inches=0.08)
    plt.close(fig)
    print(OUT / f"{STEM}.png")


if __name__ == "__main__":
    main()
