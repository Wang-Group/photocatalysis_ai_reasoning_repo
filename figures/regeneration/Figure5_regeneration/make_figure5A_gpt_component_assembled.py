from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "none"
matplotlib.rcParams["pdf.fonttype"] = 42

import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)

STEM = "figure5A_gpt_components_assembled"

RED = "#ff4f56"
TEAL = "#008b8b"
TEAL_LIGHT = "#57aaaa"
BLUE = "#464cff"
BLACK = "#000000"
WHITE = "#ffffff"
LIGHT = "#f7f7f7"
MUTED = "#666666"


def add_text(ax, x, y, s, *, size=12, color=BLACK, weight="bold", ha="left", va="top", linespacing=1.08):
    ax.text(
        x,
        y,
        s,
        transform=ax.transAxes,
        ha=ha,
        va=va,
        fontsize=size,
        color=color,
        fontweight=weight,
        family="Arial",
        linespacing=linespacing,
    )


def add_box(ax, x, y, w, h, *, edge=BLACK, face=WHITE, lw=2.1, radius=0.012, dashed=False):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        transform=ax.transAxes,
        boxstyle=f"round,pad=0.008,rounding_size={radius}",
        fc=face,
        ec=edge,
        lw=lw,
        linestyle="--" if dashed else "-",
    )
    ax.add_patch(patch)
    return patch


def add_arrow(ax, start, end, *, color=BLACK, lw=2.4, scale=17, rad=0.0):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            transform=ax.transAxes,
            arrowstyle="-|>",
            mutation_scale=scale,
            lw=lw,
            color=color,
            connectionstyle=f"arc3,rad={rad}",
            shrinkA=4,
            shrinkB=4,
        )
    )


def add_icon(ax, path: Path, x, y, w, h):
    img = mpimg.imread(path)
    ax.imshow(img, extent=(x, x + w, y, y + h), transform=ax.transAxes, zorder=3)


def lane(ax, y, *, color, substrate, observation, hypothesis, action_1, action_2, panel_letter):
    add_box(ax, 0.075, y, 0.235, 0.115, edge=color, lw=2.0, radius=0.012)
    add_text(ax, 0.095, y + 0.087, substrate, size=14.0, color=color)
    add_text(ax, 0.095, y + 0.049, observation, size=10.6, color=BLACK, weight="normal")

    add_arrow(ax, (0.312, y + 0.058), (0.360, y + 0.058), color=BLACK, scale=15)

    add_box(ax, 0.365, y - 0.004, 0.265, 0.123, edge=BLUE, lw=2.0, radius=0.012)
    add_text(ax, 0.385, y + 0.087, hypothesis[0], size=11.2, color=BLUE)
    add_text(ax, 0.385, y + 0.049, hypothesis[1], size=9.8, color=BLACK, weight="normal")

    add_arrow(ax, (0.633, y + 0.058), (0.685, y + 0.058), color=BLACK, scale=15)

    add_box(ax, 0.690, y + 0.006, 0.235, 0.104, edge=BLACK, lw=2.0, radius=0.012)
    add_text(ax, 0.710, y + 0.083, action_1, size=11.3, color=RED)
    add_text(ax, 0.710, y + 0.050, action_2, size=9.9, color=color)
    add_text(ax, 0.710, y + 0.020, f"scope in panel {panel_letter}", size=8.4, color=BLACK, weight="normal")
    add_box(ax, 0.885, y + 0.064, 0.035, 0.035, edge=color, lw=1.8, radius=0.018)
    add_text(ax, 0.9025, y + 0.088, panel_letter, size=10.2, color=color, ha="center", va="center")


def main() -> None:
    fig, ax = plt.subplots(figsize=(11.2, 8.2), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Title block: matches the white-background B/C panels.
    add_text(ax, 0.024, 0.965, "A", size=28, color=BLACK)
    add_text(ax, 0.092, 0.950, "Reasoning-Guided Condition Adaptation", size=15.8, color=TEAL_LIGHT)

    # Human -> research problem -> LLM.
    add_box(ax, 0.065, 0.760, 0.135, 0.125, edge=RED, lw=2.3, radius=0.018)
    add_icon(ax, ASSETS / "human_chemist_icon.png", 0.087, 0.782, 0.090, 0.090)
    add_text(ax, 0.132, 0.745, "Human", size=10.5, color=RED, ha="center")
    add_arrow(ax, (0.205, 0.822), (0.255, 0.822), color=RED, lw=2.6, scale=19)

    add_box(ax, 0.265, 0.760, 0.365, 0.125, edge=TEAL, lw=2.3, radius=0.016)
    add_text(ax, 0.448, 0.855, "Research problem", size=12.0, color=TEAL_LIGHT, ha="center")
    add_text(
        ax,
        0.448,
        0.815,
        "How to rescue aromatic and\nheterocyclic amines from Condition 1 failures?",
        size=9.8,
        color=TEAL_LIGHT,
        ha="center",
        va="center",
    )
    add_arrow(ax, (0.635, 0.822), (0.685, 0.822), color=BLUE, lw=2.6, scale=19)

    add_box(ax, 0.695, 0.760, 0.145, 0.125, edge=BLUE, lw=2.3, radius=0.018)
    add_icon(ax, ASSETS / "llm_robot_chemist_icon.png", 0.722, 0.782, 0.090, 0.090)
    add_text(ax, 0.767, 0.745, "LLM", size=11.0, color=BLUE, ha="center")

    add_box(ax, 0.115, 0.650, 0.740, 0.055, edge=BLACK, face=LIGHT, lw=1.9, radius=0.010)
    add_text(ax, 0.485, 0.678, "Experimental failures + literature priors", size=12.5, color=BLACK, ha="center", va="center")
    add_arrow(ax, (0.485, 0.650), (0.485, 0.612), color=TEAL_LIGHT, lw=2.3, scale=16)

    # Reasoning map.
    add_box(ax, 0.055, 0.275, 0.880, 0.320, edge=BLACK, lw=2.3, radius=0.014)
    add_text(ax, 0.495, 0.580, "Substrate-specific reasoning hypotheses", size=12.6, color=BLACK, ha="center")

    lane(
        ax,
        0.420,
        color=RED,
        substrate="Aniline",
        observation="ND / trace under Condition 1",
        hypothesis=("No alpha-amino C-H", "external reductive base needed"),
        action_1="Condition 2",
        action_2=r"Ni(acac)$_2$ + quinuclidine",
        panel_letter="B",
    )
    lane(
        ax,
        0.300,
        color=TEAL,
        substrate="Indoline",
        observation="~1% + blue solution",
        hypothesis=("Ni-amine complex formed", "alpha-C-H available; extra base needed"),
        action_1="Condition 3",
        action_2="DABCO as additional base",
        panel_letter="C",
    )

    # Take-home line, using the generated reasoning component.
    add_box(ax, 0.085, 0.085, 0.820, 0.100, edge=TEAL, lw=2.1, radius=0.018, dashed=True)
    add_icon(ax, ASSETS / "reasoning_diagnosis_icon.png", 0.108, 0.105, 0.070, 0.070)
    add_text(
        ax,
        0.535,
        0.150,
        "Reasoning links distinct failure modes to substrate-specific fixes",
        size=11.2,
        color=TEAL,
        ha="center",
    )
    add_text(
        ax,
        0.535,
        0.118,
        "Aniline -> Condition 2    |    Indoline -> DABCO-enabled Condition 3",
        size=9.8,
        color=BLACK,
        ha="center",
    )

    for suffix in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"{STEM}.{suffix}", facecolor=WHITE, bbox_inches="tight", pad_inches=0.035)
    plt.close(fig)
    print(OUT / f"{STEM}.png")


if __name__ == "__main__":
    main()
