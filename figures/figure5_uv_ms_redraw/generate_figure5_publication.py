from __future__ import annotations

import csv
import html
import io
import json
import os
import zipfile
from pathlib import Path

import matplotlib as mpl
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps


OUT_DIR = Path(__file__).resolve().parent
UV_ZIP = Path(os.environ.get("UV_ZIP", OUT_DIR / "UV.zip"))

OUT_STEM = OUT_DIR / "Figure5_UV_MS_publication"
OUT_HTML = OUT_DIR / "Figure5_UV_MS_combined.html"
OUT_META = OUT_DIR / "Figure5_UV_MS_publication_sources.json"

DOT = "\u00b7"

INK = "#111827"
AXIS = "#333333"
GRID = "#E7E7E7"
MUTED = "#6B7280"
COLORS = {
    "black": "#1F2937",
    "gray": "#8A8A8A",
    "blue": "#2563EB",
    "cyan": "#0891B2",
    "green": "#059669",
    "orange": "#D97706",
    "red": "#DC2626",
    "purple": "#7C3AED",
    "yellow": "#F2C94C",
}


def apply_style() -> None:
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "DejaVu Sans"],
            "mathtext.fontset": "custom",
            "mathtext.rm": "Arial",
            "mathtext.it": "Arial:italic",
            "mathtext.bf": "Arial:bold",
            "mathtext.default": "regular",
            "font.size": 8.0,
            "axes.titlesize": 8.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 8.0,
            "xtick.labelsize": 7.0,
            "ytick.labelsize": 7.0,
            "legend.fontsize": 6.6,
            "axes.linewidth": 0.85,
            "lines.linewidth": 1.35,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "xtick.major.width": 0.8,
            "ytick.major.width": 0.8,
            "xtick.major.size": 2.8,
            "ytick.major.size": 2.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
        }
    )


def read_zip_xlsx(member: str) -> pd.DataFrame:
    with zipfile.ZipFile(UV_ZIP) as zf:
        data = zf.read(member)
    return pd.read_excel(io.BytesIO(data), engine="openpyxl")


def make_photo_strip() -> np.ndarray:
    specs = [
        ("2.jpg", "before"),
        ("6-440nm-1h.jpg", "440 nm,\n1 h"),
        ("8-440nm-1h-expose to air.jpg", "440 nm,\n1 h (air)"),
    ]
    try:
        label_font = ImageFont.truetype("arial.ttf", 52)
    except OSError:
        label_font = None

    def liquid_components(image: Image.Image) -> list[dict[str, float]]:
        arr = np.asarray(image)
        hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)
        _, sat, val = cv2.split(hsv)
        mask = ((sat > 45) & (val > 45)).astype(np.uint8) * 255
        h, w = mask.shape
        mask[: int(0.18 * h), :] = 0
        mask[:, : int(0.03 * w)] = 0
        mask[:, int(0.97 * w) :] = 0
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8))
        n, _, stats, centroids = cv2.connectedComponentsWithStats(mask, 8)
        components = []
        for i in range(1, n):
            x, y, bw, bh, area = stats[i]
            cx, cy = centroids[i]
            if area < 400 or bh < 60 or bw < 10:
                continue
            components.append(
                {
                    "x": float(x),
                    "y": float(y),
                    "w": float(bw),
                    "h": float(bh),
                    "area": float(area),
                    "cx": float(cx),
                    "cy": float(cy),
                }
            )
        return components

    def crop_from_component(image: Image.Image, component: dict[str, float]) -> Image.Image:
        w, h = image.size
        sol_h = max(component["h"], 1.0)
        crop_h = sol_h * 1.65
        crop_w = crop_h * 0.44
        cx = component["cx"]
        center_y = component["cy"] - sol_h * 0.12
        x0 = int(round(cx - crop_w / 2))
        x1 = int(round(cx + crop_w / 2))
        y0 = int(round(center_y - crop_h / 2))
        y1 = int(round(center_y + crop_h / 2))
        pad_l = max(0, -x0)
        pad_t = max(0, -y0)
        pad_r = max(0, x1 - w)
        pad_b = max(0, y1 - h)
        if any([pad_l, pad_t, pad_r, pad_b]):
            image = ImageOps.expand(image, border=(pad_l, pad_t, pad_r, pad_b), fill="white")
            x0 += pad_l
            x1 += pad_l
            y0 += pad_t
            y1 += pad_t
        return image.crop((x0, y0, x1, y1))

    panels = []
    with zipfile.ZipFile(UV_ZIP) as zf:
        for basename, label in specs:
            match = next(name for name in zf.namelist() if Path(name).name == basename)
            image = Image.open(io.BytesIO(zf.read(match))).convert("RGB")
            image = ImageOps.exif_transpose(image)
            components = liquid_components(image)
            if not components:
                raise RuntimeError(f"No colored vial component detected for {basename}")
            target = min(components, key=lambda item: abs(item["cx"] - image.size[0] / 2) - 0.00002 * item["area"])
            crop = crop_from_component(image, target)
            panel = Image.new("RGB", (280, 380), "white")
            crop.thumbnail((240, 270), Image.LANCZOS)
            panel.paste(crop, ((280 - crop.width) // 2, 0))
            draw = ImageDraw.Draw(panel)
            draw.multiline_text(
                (140, 326),
                label,
                fill=(0, 0, 0),
                anchor="mm",
                align="center",
                spacing=0,
                font=label_font,
            )
            panels.append(panel)

    strip = Image.new("RGB", (840, 380), "white")
    for i, panel in enumerate(panels):
        strip.paste(panel, (i * 280, 0))
    strip_rgba = np.asarray(strip.convert("RGBA")).copy()
    white_background = np.all(strip_rgba[:, :, :3] >= 250, axis=2)
    strip_rgba[white_background, 3] = 0
    return strip_rgba


def read_csv_dicts(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def xy(df: pd.DataFrame, col: str, xmin: float, xmax: float) -> tuple[np.ndarray, np.ndarray]:
    x = pd.to_numeric(df["Wavelength"], errors="coerce").to_numpy(dtype=float)
    y = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    mask = np.isfinite(x) & np.isfinite(y) & (x >= xmin) & (x <= xmax)
    return x[mask], y[mask]


def style_uv_axis(ax, xlim, ylim, *, ylabel: bool = True) -> None:
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xlabel("Wavelength (nm)", labelpad=2)
    if ylabel:
        ax.set_ylabel("Absorbance", labelpad=2)
    ax.grid(True, color=GRID, lw=0.55)
    ax.set_axisbelow(True)
    for side in ["left", "bottom"]:
        ax.spines[side].set_color(AXIS)
        ax.spines[side].set_linewidth(0.85)
    ax.axvspan(440, 450, color=COLORS["yellow"], alpha=0.20, lw=0)


def panel_label(ax, label: str) -> None:
    ax.text(
        -0.18,
        1.08,
        label,
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=11,
        fontweight="bold",
        color=INK,
    )


def compact_legend(ax, **kwargs) -> None:
    default = dict(frameon=False, handlelength=1.4, handletextpad=0.35, borderaxespad=0.2, labelspacing=0.25)
    default.update(kwargs)
    leg = ax.legend(**default)
    if leg is not None:
        for line in leg.get_lines():
            line.set_linewidth(1.5)


def centered_title(ax, title: str, **kwargs) -> None:
    opts = {"loc": "center", "pad": 3}
    opts.update(kwargs)
    ax.set_title(title, **opts)


def plot_a(ax, s93: pd.DataFrame, s100: pd.DataFrame) -> None:
    panel_label(ax, "A")
    x1, y1 = xy(s100, "0.00125 M", 390, 520)
    x2, y2 = xy(s93, f"NiBr2{DOT}glyme + LiCl + 36eq THIQ", 390, 520)
    ax.plot(x1, y1, color=COLORS["gray"], ls="--", lw=1.45, label="ITX")
    ax.plot(x2, y2, color=COLORS["blue"], lw=1.65, label="Ni/LiCl/B1")
    style_uv_axis(ax, (390, 520), (0, 0.72))
    centered_title(ax, "Visible absorption")
    compact_legend(ax, loc="upper right")


def plot_b(ax, s93: pd.DataFrame) -> None:
    panel_label(ax, "B")
    series = [
        (f"NiBr2{DOT}glyme + LiCl", "0", COLORS["black"]),
        (f"NiBr2{DOT}glyme + LiCl + 1eq THIQ", "1", COLORS["gray"]),
        (f"NiBr2{DOT}glyme + LiCl + 4eq THIQ", "4", COLORS["purple"]),
        (f"NiBr2{DOT}glyme + LiCl + 12eq THIQ", "12", COLORS["cyan"]),
        (f"NiBr2{DOT}glyme + LiCl + 24eq THIQ", "24", COLORS["green"]),
        (f"NiBr2{DOT}glyme + LiCl + 36eq THIQ", "36", COLORS["orange"]),
    ]
    for col, label, color in series:
        x, y = xy(s93, col, 395, 800)
        ax.plot(x, y, color=color, lw=1.25 if label != "36" else 1.7, label=label)
    style_uv_axis(ax, (395, 800), (0, 0.64), ylabel=False)
    centered_title(ax, "B1 titration")
    compact_legend(
        ax,
        loc="upper right",
        title="eq",
        title_fontsize=6.7,
        ncol=1,
        borderaxespad=0.2,
        labelspacing=0.18,
        handlelength=1.15,
    )


def plot_c(ax) -> None:
    panel_label(ax, "C")
    spec = pd.read_csv(OUT_DIR / "stepwise_1to2_uvvis_speciation_395_800.csv")
    spectra = pd.read_csv(OUT_DIR / "stepwise_1to2_uvvis_endmember_spectra_395_800.csv")
    summary = json.loads((OUT_DIR / "stepwise_1to2_uvvis_fit_summary_395_800.json").read_text(encoding="utf-8"))

    x = spec["B1_equiv_vs_Ni"].to_numpy(dtype=float)
    y = [
        spec["f_Ni_LiCl"].to_numpy(dtype=float),
        spec["f_Ni_B1"].to_numpy(dtype=float),
        spec["f_Ni_B1_2"].to_numpy(dtype=float),
    ]
    ax.stackplot(
        x,
        y,
        labels=["Ni/LiCl", "Ni-B1", "Ni-(B1)$_2$"],
        colors=[COLORS["gray"], COLORS["blue"], COLORS["green"]],
        alpha=0.80,
        linewidth=0,
    )
    ax.set_xlim(0, 36)
    ax.set_ylim(0, 1)
    ax.set_xlabel("B1 equivalents vs Ni", labelpad=2)
    ax.set_ylabel("Fitted fraction", labelpad=2)
    ax.grid(True, color=GRID, lw=0.55)
    ax.set_axisbelow(True)
    centered_title(ax, "Stepwise Ni/B1 fit")
    dark_outline = [pe.withStroke(linewidth=2.1, foreground="white")]
    light_outline = [pe.withStroke(linewidth=1.25, foreground=INK)]
    ax.text(
        0.9,
        0.28,
        "Ni/LiCl",
        ha="center",
        va="center",
        fontsize=6.8,
        color=INK,
        fontweight="bold",
        path_effects=dark_outline,
    )
    ax.text(
        3.0,
        0.60,
        "Ni-B1",
        ha="center",
        va="center",
        fontsize=7.1,
        color="white",
        fontweight="bold",
        path_effects=light_outline,
    )
    ax.text(
        22.0,
        0.66,
        "Ni-(B1)$_2$",
        ha="center",
        va="center",
        fontsize=7.1,
        color="white",
        fontweight="bold",
        path_effects=light_outline,
    )
    k1_exp = int(np.floor(np.log10(summary["K1_M-1"])))
    k1_mant = summary["K1_M-1"] / (10**k1_exp)
    ax.text(
        0.04,
        0.94,
        f"K$_1$ = {k1_mant:.1f} $\\times$ 10$^{{{k1_exp}}}$ M$^{{-1}}$\nK$_2$ = {summary['K2_M-1']:.1f} M$^{{-1}}$",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=6.7,
        color=INK,
        path_effects=dark_outline,
    )

    iax = ax.inset_axes([0.46, 0.10, 0.50, 0.38], facecolor="white", zorder=5)
    iax.plot(
        spectra["Wavelength_nm"],
        spectra["pure_abs_Ni_LiCl_at_25mM_1mm"],
        color=COLORS["gray"],
        lw=1.15,
        label="Ni/LiCl",
    )
    iax.plot(
        spectra["Wavelength_nm"],
        spectra["pure_abs_Ni_B1_at_25mM_1mm"],
        color=COLORS["blue"],
        lw=1.15,
        label="Ni-B1",
    )
    iax.plot(
        spectra["Wavelength_nm"],
        spectra["pure_abs_Ni_B1_2_at_25mM_1mm"],
        color=COLORS["green"],
        lw=1.25,
        label="Ni-(B1)$_2$",
    )
    iax.axvspan(440, 450, color=COLORS["yellow"], alpha=0.22, lw=0)
    iax.set_xlim(395, 800)
    iax.set_xticks([400, 600, 800])
    iax.set_ylim(0, 0.62)
    centered_title(iax, "Endmember absorbance", fontsize=5.9, pad=1)
    iax.set_xlabel("nm", fontsize=5.6, labelpad=0)
    iax.set_ylabel("A", fontsize=5.6, labelpad=0)
    iax.tick_params(labelsize=5.4, length=1.8, width=0.6)
    iax.grid(True, color=GRID, lw=0.4)
    for side in ["left", "bottom"]:
        iax.spines[side].set_color(AXIS)
        iax.spines[side].set_linewidth(0.65)
    iax.spines["top"].set_visible(False)
    iax.spines["right"].set_visible(False)

    for side in ["left", "bottom"]:
        ax.spines[side].set_color(AXIS)
        ax.spines[side].set_linewidth(0.85)


def plot_d(ax, s96: pd.DataFrame) -> None:
    panel_label(ax, "D")
    series = [
        (f"NiBr2{DOT}glyme + THIQ + LiCl ", "0", COLORS["black"], "-"),
        (f"NiBr2{DOT}glyme + THIQ + LiCl + 0.4eq ITX", "0.4", COLORS["blue"], "-"),
        (f"NiBr2{DOT}glyme + THIQ + LiCl + 0.8eq ITX", "0.8", COLORS["green"], "-"),
        (f"NiBr2{DOT}glyme + THIQ + LiCl + 1.2eq ITX", "1.2", COLORS["orange"], "-"),
        ("0.8eq ITX", "ITX", COLORS["gray"], "--"),
    ]
    for col, label, color, ls in series:
        x, y = xy(s96, col, 420, 540)
        ax.plot(x, y, color=color, ls=ls, lw=1.35, label=label)
    style_uv_axis(ax, (420, 540), (0, 0.74))
    centered_title(ax, "ITX perturbation")
    compact_legend(ax, loc="upper right", title="ITX eq", title_fontsize=6.7, ncol=2, columnspacing=0.7)


def plot_e(ax, s99: pd.DataFrame) -> None:
    panel_label(ax, "E")
    series = [
        (f"NiBr2{DOT}glyme + LiCl + THIQ + ITX", "before", COLORS["black"], "-"),
        (f"NiBr2{DOT}glyme + LiCl + THIQ + ITX (irradiated)", "440 nm, 1 h", COLORS["red"], "-"),
        (f"NiBr2{DOT}glyme + LiCl + THIQ + ITX (irradiated, then exposed to air)", "440 nm, 1 h (air)", COLORS["blue"], "-"),
        (f"NiBr2{DOT}glyme + LiCl + THIQ (irradiated)", "no ITX", COLORS["gray"], "--"),
    ]
    for col, label, color, ls in series:
        x, y = xy(s99, col, 410, 800)
        ax.plot(x, y, color=color, ls=ls, lw=1.35, label=label)
    style_uv_axis(ax, (410, 800), (0, 4.35), ylabel=False)
    centered_title(ax, "Irradiation response")
    compact_legend(ax, loc="upper right", handlelength=1.1)

    photo_ax = ax.inset_axes([0.18, 0.67, 0.50, 0.31], facecolor="white", zorder=6)
    photo_ax.imshow(make_photo_strip())
    photo_ax.set_xticks([])
    photo_ax.set_yticks([])
    for spine in photo_ax.spines.values():
        spine.set_visible(False)

    inset = ax.inset_axes([0.43, 0.16, 0.54, 0.44])
    for col, _label, color, ls in series:
        x, y = xy(s99, col, 650, 800)
        inset.plot(x, y, color=color, ls=ls, lw=1.15)
    inset.set_xlim(650, 800)
    inset.set_ylim(0.02, 0.12)
    inset.set_xticks([650, 700, 750, 800])
    inset.set_yticks([0.04, 0.08, 0.12])
    inset.set_title("650-800 nm", fontsize=6.5, pad=1.0)
    inset.grid(True, color=GRID, lw=0.36)
    inset.set_axisbelow(True)
    inset.tick_params(axis="both", labelsize=6.0, length=2.0, width=0.6, pad=1.2)
    for side in ["top", "right"]:
        inset.spines[side].set_visible(False)
    for side in ["left", "bottom"]:
        inset.spines[side].set_color(AXIS)
        inset.spines[side].set_linewidth(0.6)


def select_ms_fit_row() -> dict[str, str]:
    return json.loads((OUT_DIR / "target_NiBr2_B1_DMAc2H_binned_major_fit_summary.json").read_text(encoding="utf-8"))


def plot_f(ax) -> None:
    panel_label(ax, "F")
    rows = read_csv_dicts(
        OUT_DIR / "target_NiBr2_B1_DMAc2H_binned_major_NiBr2_THIQ_DMA200_plot_data.csv"
    )
    theory_mz = np.array([float(r["theory_mz"]) for r in rows])
    theory = np.array([float(r["theory_relative_percent"]) for r in rows])
    obs_mz = []
    obs = []
    for r in rows:
        if r["obs_mz"] and r["obs_relative_percent"]:
            val = float(r["obs_relative_percent"])
            if val > 0:
                obs_mz.append(float(r["obs_mz"]))
                obs.append(val)
    obs_mz = np.array(obs_mz, dtype=float)
    obs = np.array(obs, dtype=float)
    ax.bar(theory_mz - 0.055, theory, width=0.11, color=COLORS["black"], alpha=0.90, label="calc.", zorder=3)
    ax.bar(obs_mz + 0.055, obs, width=0.11, color=COLORS["orange"], alpha=0.82, label="obs.", zorder=4)
    ax.set_xlim(523.3, 531.6)
    ax.set_ylim(0, 110)
    ax.set_xlabel("m/z", labelpad=2)
    ax.set_ylabel("Relative intensity (%)", labelpad=2)
    ax.grid(True, color=GRID, lw=0.55)
    ax.set_axisbelow(True)
    fit = select_ms_fit_row()
    centered_title(
        ax,
        f"Major isotope envelope\n[NiBr$_2$(B1)(DMA)$_2$H]$^+$; cosine = {float(fit['cosine_binned_major']):.4f}",
        pad=3,
        fontsize=7.6,
    )
    compact_legend(ax, loc="upper right")
    for side in ["left", "bottom"]:
        ax.spines[side].set_color(AXIS)
        ax.spines[side].set_linewidth(0.85)


def build_figure() -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    apply_style()

    s93 = read_zip_xlsx("UV/S93.xlsx")
    s96 = read_zip_xlsx("UV/S96.xlsx")
    s99 = read_zip_xlsx("UV/S99.xlsx")
    s100 = read_zip_xlsx("UV/S100.xlsx")

    fig = plt.figure(figsize=(11.0, 6.25), dpi=300, facecolor="white")
    gs = GridSpec(2, 3, figure=fig, wspace=0.22, hspace=0.48)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[0, 2])
    ax_d = fig.add_subplot(gs[1, 0])
    ax_e = fig.add_subplot(gs[1, 1])
    ax_f = fig.add_subplot(gs[1, 2])

    plot_a(ax_a, s93, s100)
    plot_b(ax_b, s93)
    plot_c(ax_c)
    plot_d(ax_d, s96)
    plot_e(ax_e, s99)
    plot_f(ax_f)

    fig.subplots_adjust(left=0.065, right=0.992, bottom=0.085, top=0.955, wspace=0.22, hspace=0.48)

    for suffix, kwargs in {
        ".png": {"dpi": 600},
        ".pdf": {},
        ".svg": {},
    }.items():
        fig.savefig(OUT_STEM.with_suffix(suffix), bbox_inches="tight", facecolor="white", **kwargs)
    plt.close(fig)

    meta = {
        "uv_zip": UV_ZIP.name,
        "outputs": [OUT_STEM.with_suffix(s).name for s in [".png", ".pdf", ".svg"]],
        "panels": {
            "A": ["UV/S100.xlsx", "UV/S93.xlsx"],
            "B": ["UV/S93.xlsx"],
            "C": [
                "stepwise_1to2_uvvis_speciation_395_800.csv",
                "stepwise_1to2_uvvis_endmember_spectra_395_800.csv",
                "stepwise_1to2_uvvis_fit_summary_395_800.json",
            ],
            "D": ["UV/S96.xlsx"],
            "E": ["UV/S99.xlsx"],
            "E_photo_strip": [
                "UV.zip photo basename: 2.jpg",
                "UV.zip photo basename: 6-440nm-1h.jpg",
                "UV.zip photo basename: 8-440nm-1h-expose to air.jpg",
            ],
            "F": [
                "target_NiBr2_B1_DMAc2H_binned_major_fit_summary.json",
                "target_NiBr2_B1_DMAc2H_binned_major_NiBr2_THIQ_DMA200_plot_data.csv",
            ],
        },
        "notes": [
            "Visible-region UV-vis windows are used because several raw spectra saturate at absorbance 10 in the UV/near-UV.",
            "Panel C uses an apparent stepwise 1:2 Ni/B1 fit over 395-800 nm; labels are stoichiometric fitting components and do not assign exact halide/solvent constitution.",
            "MS isotope-fit panel uses the major binned isotope envelope for the repeatable [NiBr2(B1)(DMA)2H]+ assignment; weak higher-mass theoretical peaks are not displayed because the local observed window contains unrelated background/adduct peaks.",
        ],
    }
    OUT_META.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return OUT_STEM.with_suffix(".svg")


def build_html(svg_path: Path) -> None:
    svg_rel = html.escape(svg_path.name)
    png_rel = html.escape(OUT_STEM.with_suffix(".png").name)
    pdf_rel = html.escape(OUT_STEM.with_suffix(".pdf").name)
    css = """
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 18px;
      background: #f3f4f6;
      font-family: Arial, Helvetica, sans-serif;
      color: #111827;
    }
    main {
      width: min(100%, 1320px);
      margin: 0 auto;
      background: white;
      padding: 14px;
      border: 1px solid #d1d5db;
    }
    img.figure {
      display: block;
      width: 100%;
      height: auto;
      background: white;
    }
    .links {
      width: min(100%, 1320px);
      margin: 8px auto 0;
      font-size: 12px;
      color: #4b5563;
    }
    .links a {
      color: #1f4fbf;
      text-decoration: none;
      margin-right: 12px;
    }
    @media print {
      body { padding: 0; background: white; }
      main { width: 100%; border: 0; padding: 0; }
      .links { display: none; }
    }
    """
    OUT_HTML.write_text(
        f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Figure 5 UV-Vis and MS</title>
<style>{css}</style>
</head>
<body>
<main>
  <img class="figure" src="{svg_rel}" alt="Figure 5 UV-vis and MS multi-panel figure">
</main>
<div class="links">
  <a href="{svg_rel}">SVG</a>
  <a href="{png_rel}">PNG</a>
  <a href="{pdf_rel}">PDF</a>
</div>
</body>
</html>
""",
        encoding="utf-8",
    )


def main() -> None:
    svg = build_figure()
    build_html(svg)
    print(OUT_HTML)
    print(OUT_STEM.with_suffix(".png"))
    print(OUT_STEM.with_suffix(".pdf"))
    print(OUT_STEM.with_suffix(".svg"))
    print(OUT_META)


if __name__ == "__main__":
    main()
