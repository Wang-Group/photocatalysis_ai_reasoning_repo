from __future__ import annotations

from pathlib import Path
import textwrap

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle


HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)

STEM = "figure5A_coherent_with_BC_draft"

RED = "#ff4f56"
TEAL = "#008b8b"
TEAL_LIGHT = "#57aaaa"
BLUE = "#464cff"
DARK_BLUE = "#263173"
BLACK = "#000000"
GRAY = "#f6f6f6"
WHITE = "#ffffff"
MUTED = "#666666"


def wrap(s: str, width: int) -> str:
    return "\n".join(textwrap.fill(part, width=width) for part in s.split("\n"))


def t(ax, x, y, s, size=15, color=BLACK, weight="bold", ha="left", va="top", linespacing=1.08):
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


def box(ax, x, y, w, h, edge=BLACK, face=WHITE, lw=2.2, radius=0.018, dashed=False):
    p = FancyBboxPatch(
        (x, y),
        w,
        h,
        transform=ax.transAxes,
        boxstyle=f"round,pad=0.010,rounding_size={radius}",
        fc=face,
        ec=edge,
        lw=lw,
        linestyle="--" if dashed else "-",
    )
    ax.add_patch(p)
    return p


def arrow(ax, start, end, color=BLACK, lw=2.4, scale=17, rad=0):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            transform=ax.transAxes,
            arrowstyle="-|>",
            mutation_scale=scale,
            color=color,
            lw=lw,
            connectionstyle=f"arc3,rad={rad}",
            shrinkA=6,
            shrinkB=6,
        )
    )


def simple_human(ax, cx, cy, s=1.0, color=DARK_BLUE):
    ax.add_patch(Circle((cx, cy + 0.045 * s), 0.030 * s, transform=ax.transAxes, fc="none", ec=color, lw=2.2))
    ax.add_patch(Rectangle((cx - 0.050 * s, cy - 0.055 * s), 0.100 * s, 0.075 * s, transform=ax.transAxes, fc="none", ec=color, lw=2.2))
    ax.plot([cx - 0.040 * s, cx + 0.040 * s], [cy - 0.055 * s, cy - 0.055 * s], transform=ax.transAxes, color=color, lw=2.2)
    ax.plot([cx - 0.022 * s, cx + 0.022 * s], [cy + 0.050 * s, cy + 0.050 * s], transform=ax.transAxes, color=color, lw=2.2)
    ax.add_patch(Circle((cx - 0.012 * s, cy + 0.043 * s), 0.0035 * s, transform=ax.transAxes, fc=color, ec=color))
    ax.add_patch(Circle((cx + 0.012 * s, cy + 0.043 * s), 0.0035 * s, transform=ax.transAxes, fc=color, ec=color))


def simple_robot(ax, cx, cy, s=1.0):
    ax.add_patch(FancyBboxPatch((cx - 0.045 * s, cy - 0.010 * s), 0.090 * s, 0.060 * s,
                                transform=ax.transAxes, boxstyle="round,pad=0.004,rounding_size=0.015",
                                fc="none", ec=DARK_BLUE, lw=2.2))
    ax.add_patch(Circle((cx - 0.018 * s, cy + 0.020 * s), 0.005 * s, transform=ax.transAxes, fc=DARK_BLUE, ec=DARK_BLUE))
    ax.add_patch(Circle((cx + 0.018 * s, cy + 0.020 * s), 0.005 * s, transform=ax.transAxes, fc=DARK_BLUE, ec=DARK_BLUE))
    ax.plot([cx - 0.020 * s, cx + 0.020 * s], [cy + 0.002 * s, cy + 0.002 * s], transform=ax.transAxes, color=DARK_BLUE, lw=1.9)
    ax.plot([cx, cx], [cy + 0.050 * s, cy + 0.075 * s], transform=ax.transAxes, color=DARK_BLUE, lw=2.0)
    ax.add_patch(Circle((cx, cy + 0.082 * s), 0.007 * s, transform=ax.transAxes, fc="none", ec=RED, lw=1.8))
    ax.add_patch(Rectangle((cx - 0.045 * s, cy - 0.080 * s), 0.090 * s, 0.060 * s, transform=ax.transAxes, fc="none", ec=DARK_BLUE, lw=2.2))


def flask(ax, cx, cy, s=1.0, color=RED, fill="#ffe9ea"):
    pts = [
        (cx - 0.016 * s, cy + 0.050 * s),
        (cx + 0.016 * s, cy + 0.050 * s),
        (cx + 0.016 * s, cy + 0.005 * s),
        (cx + 0.050 * s, cy - 0.060 * s),
        (cx - 0.050 * s, cy - 0.060 * s),
        (cx - 0.016 * s, cy + 0.005 * s),
    ]
    ax.add_patch(Polygon(pts, transform=ax.transAxes, closed=True, fc="none", ec=color, lw=2.2))
    ax.add_patch(Polygon([(cx - 0.036 * s, cy - 0.045 * s), (cx + 0.036 * s, cy - 0.045 * s),
                          (cx + 0.022 * s, cy - 0.020 * s), (cx - 0.022 * s, cy - 0.020 * s)],
                         transform=ax.transAxes, closed=True, fc=fill, ec="none"))


def mini_condition(ax, x, y, label, headline, details, color, panel_letter):
    box(ax, x, y, 0.245, 0.095, edge=BLACK, face=WHITE, lw=1.9, radius=0.010)
    t(ax, x + 0.016, y + 0.077, label, size=11.8, color=RED)
    t(ax, x + 0.016, y + 0.047, headline, size=10.3, color=color)
    t(ax, x + 0.016, y + 0.021, details, size=8.7, color=BLACK, weight="normal")
    circ = Circle((x + 0.220, y + 0.070), 0.018, transform=ax.transAxes, fc=WHITE, ec=color, lw=1.8)
    ax.add_patch(circ)
    t(ax, x + 0.220, y + 0.081, panel_letter, size=10.8, color=color, ha="center", va="center")


def main() -> None:
    fig, ax = plt.subplots(figsize=(12.0, 8.4), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    # Panel heading in the same white-background language as panels B/C.
    t(ax, 0.020, 0.970, "A", size=31, color=BLACK)
    t(ax, 0.092, 0.956, "Reasoning-Guided Condition Adaptation", size=19, color=TEAL_LIGHT)

    # Input chain.
    box(ax, 0.060, 0.790, 0.130, 0.115, edge=RED, face=WHITE, lw=2.3, radius=0.016)
    simple_human(ax, 0.107, 0.840, s=0.80)
    flask(ax, 0.157, 0.840, s=0.58, color=RED)
    t(ax, 0.125, 0.780, "Human", size=11.5, color=RED, ha="center")

    arrow(ax, (0.194, 0.846), (0.244, 0.846), color=RED, lw=2.6, scale=20)

    box(ax, 0.260, 0.790, 0.360, 0.115, edge=TEAL, face=WHITE, lw=2.2, radius=0.014)
    t(ax, 0.440, 0.880, "Research problem", size=13.0, color=TEAL_LIGHT, ha="center")
    t(
        ax,
        0.440,
        0.838,
        "How to rescue aromatic and\nheterocyclic amines from Condition 1 failures?",
        size=10.8,
        color=TEAL_LIGHT,
        ha="center",
        va="center",
    )

    arrow(ax, (0.623, 0.846), (0.670, 0.846), color=BLUE, lw=2.6, scale=20)

    box(ax, 0.690, 0.790, 0.130, 0.115, edge=BLUE, face=WHITE, lw=2.3, radius=0.016)
    simple_robot(ax, 0.752, 0.842, s=0.75)
    flask(ax, 0.792, 0.842, s=0.55, color=RED)
    t(ax, 0.755, 0.780, "LLM", size=12.3, color=BLUE, ha="center")

    box(ax, 0.080, 0.688, 0.795, 0.055, edge=BLACK, face=GRAY, lw=1.8, radius=0.010)
    t(ax, 0.478, 0.716, "Experimental failures + literature priors", size=13.8, color=BLACK, ha="center", va="center")

    arrow(ax, (0.478, 0.688), (0.478, 0.642), color=TEAL_LIGHT, lw=2.4, scale=18)

    # Diagnosis matrix.
    box(ax, 0.055, 0.295, 0.860, 0.335, edge=BLACK, face=WHITE, lw=2.2, radius=0.012)
    t(ax, 0.485, 0.607, "Substrate-specific reasoning diagnosis", size=16.2, color=BLACK, ha="center")

    # Aniline lane.
    box(ax, 0.080, 0.445, 0.205, 0.070, edge=RED, face=WHITE, lw=1.8, radius=0.010)
    t(ax, 0.096, 0.494, "Aniline", size=12.7, color=RED)
    t(ax, 0.096, 0.468, "ND / trace under Condition 1", size=9.6, color=BLACK, weight="normal")
    arrow(ax, (0.290, 0.480), (0.345, 0.480), color=BLACK, lw=2.0, scale=15)

    box(ax, 0.355, 0.432, 0.240, 0.095, edge=BLUE, face=WHITE, lw=1.8, radius=0.010)
    t(ax, 0.372, 0.502, "No alpha-amino C-H", size=11.3, color=BLUE)
    t(ax, 0.372, 0.472, "external reductive base needed", size=9.7, color=BLACK, weight="normal")
    arrow(ax, (0.600, 0.480), (0.645, 0.480), color=BLACK, lw=2.0, scale=15)

    mini_condition(
        ax,
        0.655,
        0.438,
        "Condition 2",
        r"Ni(acac)$_2$ + quinuclidine",
        "scope in panel B",
        RED,
        "B",
    )

    # Indoline lane.
    box(ax, 0.080, 0.345, 0.205, 0.070, edge=TEAL, face=WHITE, lw=1.8, radius=0.010)
    t(ax, 0.096, 0.394, "Indoline", size=12.7, color=TEAL)
    t(ax, 0.096, 0.368, "~1% + blue solution", size=9.6, color=BLACK, weight="normal")
    arrow(ax, (0.290, 0.380), (0.345, 0.380), color=BLACK, lw=2.0, scale=15)

    box(ax, 0.355, 0.332, 0.240, 0.095, edge=BLUE, face=WHITE, lw=1.8, radius=0.010)
    t(ax, 0.372, 0.402, "Blue Ni-amine complex", size=11.3, color=BLUE)
    t(ax, 0.372, 0.372, "alpha-amino C-H available", size=9.7, color=BLACK, weight="normal")
    arrow(ax, (0.600, 0.380), (0.645, 0.380), color=BLACK, lw=2.0, scale=15)

    mini_condition(
        ax,
        0.655,
        0.335,
        "Condition 3",
        "DABCO",
        "scope in panel C",
        TEAL,
        "C",
    )

    # Take-home box.
    box(ax, 0.070, 0.105, 0.820, 0.105, edge=TEAL, face=WHITE, lw=2.1, radius=0.018, dashed=True)
    simple_robot(ax, 0.115, 0.155, s=0.56)
    flask(ax, 0.152, 0.155, s=0.48, color=RED)
    t(ax, 0.520, 0.180, "Reasoning separates one general failure into two actionable manifolds", size=13.2, color=TEAL, ha="center")
    t(ax, 0.520, 0.145, "Aromatic amines -> Condition 2    |    Heterocyclic amines -> Condition 3", size=11.0, color=BLACK, ha="center")

    for suffix in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"{STEM}.{suffix}", facecolor=WHITE, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print(OUT / f"{STEM}.png")


if __name__ == "__main__":
    main()
