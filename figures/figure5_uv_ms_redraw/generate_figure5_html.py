from __future__ import annotations

import csv
import html
import io
import json
import math
import zipfile
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_UV_ZIP = Path(r"C:\Users\yibinjiang\Downloads\UV.zip")
OUT_DIR = ROOT / "figure5_redraw"
OUT_HTML = OUT_DIR / "Figure5_UV_MS_combined.html"
OUT_META = OUT_DIR / "Figure5_UV_MS_sources.json"

FIT_DIR = ROOT / "UV-Visible titration experiments and equilibrium constants"
MS_DIR = ROOT / "20260603" / "MS_fit_results"


COLORS = {
    "black": "#222222",
    "gray": "#8a8a8a",
    "light_gray": "#d7d7d7",
    "blue": "#1f77b4",
    "orange": "#d95f02",
    "green": "#2ca02c",
    "purple": "#7b61b8",
    "red": "#c23b22",
    "teal": "#0f8b8d",
    "yellow": "#f2c94c",
}

DOT = "\u00b7"


def read_zip_xlsx(zip_path: Path, member: str) -> pd.DataFrame:
    with zipfile.ZipFile(zip_path) as zf:
        data = zf.read(member)
    return pd.read_excel(io.BytesIO(data), engine="openpyxl")


def read_csv_dicts(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def finite_pairs(df: pd.DataFrame, x_col: str, y_col: str, x_min: float, x_max: float) -> list[tuple[float, float]]:
    x = pd.to_numeric(df[x_col], errors="coerce")
    y = pd.to_numeric(df[y_col], errors="coerce")
    mask = x.notna() & y.notna() & (x >= x_min) & (x <= x_max)
    return [(float(a), float(b)) for a, b in zip(x[mask], y[mask])]


def nice_ticks(vmin: float, vmax: float, count: int = 5) -> list[float]:
    if vmax <= vmin:
        return [vmin]
    span = vmax - vmin
    raw = span / max(count - 1, 1)
    mag = 10 ** math.floor(math.log10(raw))
    norm = raw / mag
    if norm < 1.5:
        step = 1 * mag
    elif norm < 3:
        step = 2 * mag
    elif norm < 7:
        step = 5 * mag
    else:
        step = 10 * mag
    start = math.ceil(vmin / step) * step
    ticks = []
    val = start
    while val <= vmax + step * 0.5:
        ticks.append(round(val, 10))
        val += step
    return ticks


def fmt_tick(v: float) -> str:
    if abs(v) >= 100:
        return f"{v:.0f}"
    if abs(v) >= 10:
        return f"{v:.0f}" if abs(v - round(v)) < 1e-8 else f"{v:.1f}"
    if abs(v) >= 1:
        return f"{v:.0f}" if abs(v - round(v)) < 1e-8 else f"{v:.1f}"
    return f"{v:.1f}"


def path_from_points(
    pts: list[tuple[float, float]],
    sx,
    sy,
    y_clip_min: float | None = None,
    y_clip_max: float | None = None,
) -> str:
    parts: list[str] = []
    for i, (x, y) in enumerate(pts):
        if y_clip_min is not None:
            y = max(y_clip_min, y)
        if y_clip_max is not None:
            y = min(y_clip_max, y)
        cmd = "M" if i == 0 else "L"
        parts.append(f"{cmd}{sx(x):.2f},{sy(y):.2f}")
    return " ".join(parts)


def svg_text(x: float, y: float, text: str, cls: str = "", anchor: str = "start", extra: str = "") -> str:
    class_attr = f' class="{cls}"' if cls else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{class_attr} {extra}>{html.escape(text)}</text>'


def line_plot_svg(
    panel_id: str,
    title: str,
    datasets: list[dict],
    x_range: tuple[float, float],
    y_range: tuple[float, float],
    x_label: str = "Wavelength (nm)",
    y_label: str = "Absorbance",
    width: int = 560,
    height: int = 390,
    legend_cols: int = 1,
    highlight: tuple[float, float] | None = (440, 450),
    subtitle: str | None = None,
) -> str:
    left, right, top, bottom = 70, 20, 58, 62
    plot_w = width - left - right
    plot_h = height - top - bottom
    x0, x1 = x_range
    y0, y1 = y_range

    def sx(v: float) -> float:
        return left + (v - x0) / (x1 - x0) * plot_w

    def sy(v: float) -> float:
        return top + (y1 - v) / (y1 - y0) * plot_h

    clip_id = f"clip-{panel_id}"
    out = [
        f'<svg class="panel-svg" viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(title)}">',
        "<defs>",
        f'<clipPath id="{clip_id}"><rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}"/></clipPath>',
        "</defs>",
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>',
        svg_text(10, 24, panel_id, "panel-letter"),
        svg_text(42, 24, title, "panel-title"),
    ]
    if subtitle:
        out.append(svg_text(42, 44, subtitle, "panel-subtitle"))

    if highlight:
        hx0, hx1 = max(x0, highlight[0]), min(x1, highlight[1])
        if hx1 > hx0:
            out.append(
                f'<rect x="{sx(hx0):.2f}" y="{top}" width="{sx(hx1)-sx(hx0):.2f}" '
                f'height="{plot_h}" fill="#f3d15d" opacity="0.22"/>'
            )
            out.append(svg_text((sx(hx0) + sx(hx1)) / 2, top + 16, "440-450 nm", "band-label", "middle"))

    for tick in nice_ticks(x0, x1, 6):
        px = sx(tick)
        out.append(f'<line x1="{px:.2f}" x2="{px:.2f}" y1="{top}" y2="{top + plot_h}" class="grid-line"/>')
        out.append(f'<line x1="{px:.2f}" x2="{px:.2f}" y1="{top + plot_h}" y2="{top + plot_h + 5}" class="axis-tick"/>')
        out.append(svg_text(px, top + plot_h + 22, fmt_tick(tick), "tick-label", "middle"))

    for tick in nice_ticks(y0, y1, 5):
        py = sy(tick)
        out.append(f'<line x1="{left}" x2="{left + plot_w}" y1="{py:.2f}" y2="{py:.2f}" class="grid-line"/>')
        out.append(f'<line x1="{left - 5}" x2="{left}" y1="{py:.2f}" y2="{py:.2f}" class="axis-tick"/>')
        out.append(svg_text(left - 10, py + 4, fmt_tick(tick), "tick-label", "end"))

    out.append(f'<rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" class="axis-box"/>')
    out.append(svg_text(left + plot_w / 2, height - 18, x_label, "axis-label", "middle"))
    out.append(
        f'<text x="18" y="{top + plot_h / 2:.1f}" text-anchor="middle" class="axis-label" '
        f'transform="rotate(-90 18 {top + plot_h / 2:.1f})">{html.escape(y_label)}</text>'
    )

    out.append(f'<g clip-path="url(#{clip_id})">')
    for ds in datasets:
        pts = ds["points"]
        d = path_from_points(pts, sx, sy, y0, y1)
        dash = f' stroke-dasharray="{ds.get("dash")}"' if ds.get("dash") else ""
        opacity = ds.get("opacity", 1)
        width_px = ds.get("width", 2.3)
        out.append(
            f'<path d="{d}" fill="none" stroke="{ds["color"]}" stroke-width="{width_px}" '
            f'stroke-linejoin="round" stroke-linecap="round" opacity="{opacity}"{dash}/>'
        )
    out.append("</g>")

    legend_x = left + 8
    legend_y = top + 14 if subtitle is None else top + 28
    row_h = 18
    col_w = plot_w / max(legend_cols, 1)
    for i, ds in enumerate(datasets):
        col = i % legend_cols
        row = i // legend_cols
        lx = legend_x + col * col_w
        ly = legend_y + row * row_h
        dash = f' stroke-dasharray="{ds.get("dash")}"' if ds.get("dash") else ""
        out.append(
            f'<line x1="{lx:.1f}" x2="{lx+22:.1f}" y1="{ly:.1f}" y2="{ly:.1f}" '
            f'stroke="{ds["color"]}" stroke-width="2.8"{dash}/>'
        )
        out.append(svg_text(lx + 28, ly + 4, ds["label"], "legend-label"))

    out.append("</svg>")
    return "\n".join(out)


def stacked_area_svg(
    panel_id: str,
    title: str,
    rows: list[dict[str, float]],
    width: int = 560,
    height: int = 390,
) -> str:
    left, right, top, bottom = 70, 22, 58, 62
    plot_w = width - left - right
    plot_h = height - top - bottom
    x_vals = [r["THIQ_eq"] for r in rows]
    x0, x1 = min(x_vals), max(x_vals)

    def sx(v: float) -> float:
        return left + (v - x0) / (x1 - x0) * plot_w

    def sy(v: float) -> float:
        return top + (1 - v) * plot_h

    species = [
        ("H_frac", "H", COLORS["gray"]),
        ("HG_frac", "HG", COLORS["blue"]),
        ("HG2_frac", "HG2", COLORS["green"]),
        ("HG3_frac", "HG3", COLORS["orange"]),
    ]
    cumul = [0.0] * len(rows)
    areas = []
    for key, label, color in species:
        lower = cumul[:]
        vals = [float(r[key]) for r in rows]
        upper = [a + b for a, b in zip(lower, vals)]
        cumul = upper
        top_pts = [(float(rows[i]["THIQ_eq"]), upper[i]) for i in range(len(rows))]
        bottom_pts = [(float(rows[i]["THIQ_eq"]), lower[i]) for i in range(len(rows) - 1, -1, -1)]
        d = []
        for i, (x, y) in enumerate(top_pts + bottom_pts):
            d.append(("M" if i == 0 else "L") + f"{sx(x):.2f},{sy(y):.2f}")
        d.append("Z")
        areas.append((label, color, " ".join(d)))

    out = [
        f'<svg class="panel-svg" viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(title)}">',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>',
        svg_text(10, 24, panel_id, "panel-letter"),
        svg_text(42, 24, title, "panel-title"),
        svg_text(42, 44, "Global 1:3 stepwise fit from S93 spectra", "panel-subtitle"),
    ]
    for tick in [0, 6, 12, 18, 24, 30, 36]:
        px = sx(tick)
        out.append(f'<line x1="{px:.2f}" x2="{px:.2f}" y1="{top}" y2="{top + plot_h}" class="grid-line"/>')
        out.append(f'<line x1="{px:.2f}" x2="{px:.2f}" y1="{top + plot_h}" y2="{top + plot_h + 5}" class="axis-tick"/>')
        out.append(svg_text(px, top + plot_h + 22, fmt_tick(tick), "tick-label", "middle"))
    for tick in [0, 0.25, 0.5, 0.75, 1.0]:
        py = sy(tick)
        out.append(f'<line x1="{left}" x2="{left + plot_w}" y1="{py:.2f}" y2="{py:.2f}" class="grid-line"/>')
        out.append(f'<line x1="{left - 5}" x2="{left}" y1="{py:.2f}" y2="{py:.2f}" class="axis-tick"/>')
        out.append(svg_text(left - 10, py + 4, f"{tick:.2f}".rstrip("0").rstrip("."), "tick-label", "end"))
    for label, color, d in areas:
        out.append(f'<path d="{d}" fill="{color}" opacity="0.78" stroke="none"/>')
    out.append(f'<rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" class="axis-box"/>')
    out.append(svg_text(left + plot_w / 2, height - 18, "THIQ equivalents vs Ni", "axis-label", "middle"))
    out.append(
        f'<text x="18" y="{top + plot_h / 2:.1f}" text-anchor="middle" class="axis-label" '
        f'transform="rotate(-90 18 {top + plot_h / 2:.1f})">Fraction of Ni species</text>'
    )
    lx = left + 8
    ly = top + 16
    for i, (key, label, color) in enumerate(species):
        y = ly + i * 18
        out.append(f'<rect x="{lx:.1f}" y="{y-10:.1f}" width="14" height="10" fill="{color}" opacity="0.78"/>')
        out.append(svg_text(lx + 20, y, label, "legend-label"))
    out.append(svg_text(left + plot_w - 4, top + 24, "36 eq: HG2 71%, HG3 26%", "annotation", "end"))
    out.append("</svg>")
    return "\n".join(out)


def ms_plot_svg(panel_id: str, title: str, plot_rows: list[dict[str, str]], fit_row: dict[str, str]) -> str:
    width, height = 560, 390
    left, right, top, bottom = 72, 20, 58, 62
    plot_w = width - left - right
    plot_h = height - top - bottom
    x0, x1 = 480.4, 491.2
    y0, y1 = 0, 110

    def sx(v: float) -> float:
        return left + (v - x0) / (x1 - x0) * plot_w

    def sy(v: float) -> float:
        return top + (y1 - v) / (y1 - y0) * plot_h

    out = [
        f'<svg class="panel-svg" viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(title)}">',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>',
        svg_text(10, 24, panel_id, "panel-letter"),
        svg_text(42, 24, title, "panel-title"),
        svg_text(42, 44, "[NiBr2(C18H20N2)+H]+, positive-mode MS", "panel-subtitle"),
    ]
    for tick in [480, 482, 484, 486, 488, 490]:
        px = sx(tick)
        out.append(f'<line x1="{px:.2f}" x2="{px:.2f}" y1="{top}" y2="{top + plot_h}" class="grid-line"/>')
        out.append(f'<line x1="{px:.2f}" x2="{px:.2f}" y1="{top + plot_h}" y2="{top + plot_h + 5}" class="axis-tick"/>')
        out.append(svg_text(px, top + plot_h + 22, str(tick), "tick-label", "middle"))
    for tick in [0, 25, 50, 75, 100]:
        py = sy(tick)
        out.append(f'<line x1="{left}" x2="{left + plot_w}" y1="{py:.2f}" y2="{py:.2f}" class="grid-line"/>')
        out.append(f'<line x1="{left - 5}" x2="{left}" y1="{py:.2f}" y2="{py:.2f}" class="axis-tick"/>')
        out.append(svg_text(left - 10, py + 4, str(tick), "tick-label", "end"))
    out.append(f'<rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" class="axis-box"/>')

    for r in plot_rows:
        mz = float(r["theory_mz"])
        rel = float(r["theory_relative_percent"])
        px = sx(mz)
        out.append(
            f'<rect x="{px-2.0:.2f}" y="{sy(rel):.2f}" width="4" height="{top + plot_h - sy(rel):.2f}" '
            f'fill="#ffffff" stroke="{COLORS["black"]}" stroke-width="1.4"/>'
        )
    for r in plot_rows:
        obs_mz = r.get("obs_mz", "")
        obs_rel = r.get("obs_relative_percent", "")
        if not obs_mz or not obs_rel:
            continue
        mz = float(obs_mz)
        rel = float(obs_rel)
        if rel <= 0:
            continue
        px = sx(mz)
        out.append(
            f'<rect x="{px+2.0:.2f}" y="{sy(rel):.2f}" width="4" height="{top + plot_h - sy(rel):.2f}" '
            f'fill="{COLORS["orange"]}" opacity="0.85"/>'
        )

    out.append(svg_text(left + plot_w / 2, height - 18, "m/z", "axis-label", "middle"))
    out.append(
        f'<text x="18" y="{top + plot_h / 2:.1f}" text-anchor="middle" class="axis-label" '
        f'transform="rotate(-90 18 {top + plot_h / 2:.1f})">Relative intensity (%)</text>'
    )
    lx, ly = left + 8, top + 16
    out.append(f'<rect x="{lx:.1f}" y="{ly-10:.1f}" width="14" height="10" fill="#ffffff" stroke="{COLORS["black"]}" stroke-width="1.4"/>')
    out.append(svg_text(lx + 20, ly, "theory", "legend-label"))
    out.append(f'<rect x="{lx+84:.1f}" y="{ly-10:.1f}" width="14" height="10" fill="{COLORS["orange"]}" opacity="0.85"/>')
    out.append(svg_text(lx + 104, ly, "observed", "legend-label"))
    cosine = float(fit_row["cosine"])
    err = fit_row["weighted_abs_mass_error_da"]
    out.append(svg_text(left + plot_w - 4, top + 24, f"cosine = {cosine:.3f}; error = {float(err):.4f} Da", "annotation", "end"))
    out.append(svg_text(left + plot_w - 4, top + 43, "supports Ni/B1/Br manifold, not a single isolated structure", "annotation", "end"))
    out.append("</svg>")
    return "\n".join(out)


def select_ms_fit_row() -> dict[str, str]:
    rows = read_csv_dicts(MS_DIR / "target_complex_fits.csv")
    for r in rows:
        if (
            r["sample"] == "NiBr2+THIQ-5ul-495ulDMA-200-(+).d.csv"
            and r["candidate"] == "[NiBr2(C18H20N2)+H]+ target neutral adduct"
        ):
            return r
    raise RuntimeError("Could not find representative MS fit row.")


def build_html(uv_zip: Path = DEFAULT_UV_ZIP) -> str:
    if not uv_zip.exists():
        raise FileNotFoundError(f"UV zip not found: {uv_zip}")

    s93 = read_zip_xlsx(uv_zip, "UV/S93.xlsx")
    s96 = read_zip_xlsx(uv_zip, "UV/S96.xlsx")
    s99 = read_zip_xlsx(uv_zip, "UV/S99.xlsx")
    s100 = read_zip_xlsx(uv_zip, "UV/S100.xlsx")

    dist_rows = [
        {k: float(v) for k, v in row.items()}
        for row in read_csv_dicts(FIT_DIR / "uvvis_ni_li_thiq_species_distribution_1to3.csv")
    ]
    ms_rows = read_csv_dicts(MS_DIR / "isotope_overlay_plots" / "target_NiBr2_THIQ_THIQ_minus_2H_protonated_dibromide_DMA200_plot_data.csv")
    ms_fit = select_ms_fit_row()

    wave = "Wavelength"
    panel_a = line_plot_svg(
        "A",
        "Visible absorption near the productive excitation window",
        [
            {
                "label": "ITX, 0.00125 M, 10 mm",
                "points": finite_pairs(s100, wave, "0.00125 M", 380, 520),
                "color": COLORS["gray"],
                "dash": "5 4",
                "width": 2.2,
            },
            {
                "label": "Ni/LiCl/B1, 36 eq B1, 1 mm",
                "points": finite_pairs(s93, wave, f"NiBr2{DOT}glyme + LiCl + 36eq THIQ", 380, 520),
                "color": COLORS["blue"],
                "width": 2.8,
            },
        ],
        (380, 520),
        (0, 0.65),
        legend_cols=1,
        subtitle="Free ITX is essentially dark at 440-450 nm; Ni/B1/LiCl mixture absorbs.",
    )

    s93_cols = [
        (f"NiBr2{DOT}glyme + LiCl", "0 eq B1", COLORS["black"]),
        (f"NiBr2{DOT}glyme + LiCl + 1eq THIQ", "1 eq", COLORS["gray"]),
        (f"NiBr2{DOT}glyme + LiCl + 4eq THIQ", "4 eq", COLORS["purple"]),
        (f"NiBr2{DOT}glyme + LiCl + 12eq THIQ", "12 eq", COLORS["teal"]),
        (f"NiBr2{DOT}glyme + LiCl + 24eq THIQ", "24 eq", COLORS["green"]),
        (f"NiBr2{DOT}glyme + LiCl + 36eq THIQ", "36 eq", COLORS["orange"]),
    ]
    panel_b = line_plot_svg(
        "B",
        "Ni/LiCl/B1 titration forms a 440-nm-region absorber",
        [
            {
                "label": label,
                "points": finite_pairs(s93, wave, col, 395, 700),
                "color": color,
                "width": 2.1 if label != "36 eq" else 2.8,
            }
            for col, label, color in s93_cols
        ],
        (395, 700),
        (0, 0.62),
        legend_cols=2,
        subtitle="S93 raw spectra, 1 mm cuvette, B1 = THIQ.",
    )

    panel_c = stacked_area_svg("C", "Fitted Ni/B1 speciation from S93", dist_rows)

    panel_d = line_plot_svg(
        "D",
        "ITX perturbation of the Ni/LiCl/B1 visible band",
        [
            {
                "label": "Ni/B1/LiCl",
                "points": finite_pairs(s96, wave, f"NiBr2{DOT}glyme + THIQ + LiCl ", 420, 540),
                "color": COLORS["black"],
                "width": 2.6,
            },
            {
                "label": "+0.4 eq ITX",
                "points": finite_pairs(s96, wave, f"NiBr2{DOT}glyme + THIQ + LiCl + 0.4eq ITX", 420, 540),
                "color": COLORS["blue"],
            },
            {
                "label": "+0.8 eq ITX",
                "points": finite_pairs(s96, wave, f"NiBr2{DOT}glyme + THIQ + LiCl + 0.8eq ITX", 420, 540),
                "color": COLORS["green"],
            },
            {
                "label": "+1.2 eq ITX",
                "points": finite_pairs(s96, wave, f"NiBr2{DOT}glyme + THIQ + LiCl + 1.2eq ITX", 420, 540),
                "color": COLORS["orange"],
            },
            {
                "label": "0.8 eq ITX only",
                "points": finite_pairs(s96, wave, "0.8eq ITX", 420, 540),
                "color": COLORS["gray"],
                "dash": "5 4",
            },
        ],
        (420, 540),
        (0, 0.72),
        legend_cols=2,
        subtitle="S96 raw spectra, visible region only to avoid saturated ITX UV band.",
    )

    panel_e = line_plot_svg(
        "E",
        "Irradiation generates an air-reversible visible species",
        [
            {
                "label": "before irradiation, +ITX",
                "points": finite_pairs(s99, wave, f"NiBr2{DOT}glyme + LiCl + THIQ + ITX", 410, 540),
                "color": COLORS["black"],
                "width": 2.5,
            },
            {
                "label": "440-450 nm, 1 h, +ITX",
                "points": finite_pairs(s99, wave, f"NiBr2{DOT}glyme + LiCl + THIQ + ITX (irradiated)", 410, 540),
                "color": COLORS["red"],
                "width": 2.8,
            },
            {
                "label": "irradiated, then air",
                "points": finite_pairs(s99, wave, f"NiBr2{DOT}glyme + LiCl + THIQ + ITX (irradiated, then exposed to air)", 410, 540),
                "color": COLORS["blue"],
                "width": 2.5,
            },
            {
                "label": "irradiated, no ITX",
                "points": finite_pairs(s99, wave, f"NiBr2{DOT}glyme + LiCl + THIQ (irradiated)", 410, 540),
                "color": COLORS["gray"],
                "dash": "5 4",
                "width": 2.1,
            },
        ],
        (410, 540),
        (0, 4.05),
        legend_cols=1,
        subtitle="S99 raw spectra; sealed sample irradiated, then exposed to air.",
    )

    panel_f = ms_plot_svg(
        "F",
        "Representative Ni/B1/Br isotope-envelope match",
        ms_rows,
        ms_fit,
    )

    css = """
    :root {
      --ink: #1f1f1f;
      --muted: #555555;
      --grid: #e7e7e7;
      --rule: #242424;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 24px;
      background: #f5f5f5;
      color: var(--ink);
      font-family: Arial, Helvetica, sans-serif;
    }
    .figure-stage {
      width: 1760px;
      margin: 0 auto;
      background: white;
      padding: 28px;
      border: 1px solid #d8d8d8;
    }
    .panel-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 18px 18px;
    }
    .panel {
      border: 1px solid #dcdcdc;
      background: white;
      min-height: 390px;
    }
    .panel-svg {
      display: block;
      width: 100%;
      height: auto;
      font-family: Arial, Helvetica, sans-serif;
    }
    .panel-letter {
      font-size: 25px;
      font-weight: 700;
      fill: var(--ink);
    }
    .panel-title {
      font-size: 17px;
      font-weight: 700;
      fill: var(--ink);
    }
    .panel-subtitle {
      font-size: 11.5px;
      fill: var(--muted);
    }
    .axis-label {
      font-size: 13px;
      fill: var(--ink);
    }
    .tick-label {
      font-size: 11.5px;
      fill: var(--ink);
    }
    .legend-label {
      font-size: 11.5px;
      fill: var(--ink);
    }
    .annotation {
      font-size: 11.5px;
      fill: #333333;
      font-weight: 700;
    }
    .band-label {
      font-size: 10.5px;
      fill: #7a5c00;
      font-weight: 700;
    }
    .grid-line {
      stroke: var(--grid);
      stroke-width: 1;
    }
    .axis-tick {
      stroke: var(--rule);
      stroke-width: 1.2;
    }
    .axis-box {
      fill: none;
      stroke: var(--rule);
      stroke-width: 1.2;
    }
    .source-note {
      width: 1760px;
      margin: 10px auto 0;
      color: #444444;
      font-size: 12px;
      line-height: 1.35;
      font-family: Arial, Helvetica, sans-serif;
    }
    @media print {
      body { padding: 0; background: white; }
      .figure-stage { border: none; margin: 0; }
      .source-note { display: none; }
    }
    """

    panels = "\n".join(
        f'<section class="panel">{panel}</section>'
        for panel in [panel_a, panel_b, panel_c, panel_d, panel_e, panel_f]
    )
    sources = {
        "uv_zip": str(uv_zip),
        "uv_panels": {
            "A": ["UV/S100.xlsx", "UV/S93.xlsx"],
            "B": ["UV/S93.xlsx"],
            "C": [str(FIT_DIR / "uvvis_ni_li_thiq_species_distribution_1to3.csv")],
            "D": ["UV/S96.xlsx"],
            "E": ["UV/S99.xlsx"],
            "F": [
                str(MS_DIR / "target_complex_fits.csv"),
                str(MS_DIR / "isotope_overlay_plots" / "target_NiBr2_THIQ_THIQ_minus_2H_protonated_dibromide_DMA200_plot_data.csv"),
            ],
        },
        "ms_fit_row": ms_fit,
    }
    OUT_META.write_text(json.dumps(sources, indent=2), encoding="utf-8")

    source_note = (
        "Draft Figure 5 assembled from raw UV-vis files in UV.zip: S93, S96, S99, S100; "
        "speciation from the S93 global-fit output; MS isotope fit from 20260603/MS_fit_results. "
        "The UV-vis panels emphasize the visible region because several raw spectra saturate at absorbance 10 in the UV/near-UV."
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Figure 5 UV-Vis and MS Draft</title>
<style>{css}</style>
</head>
<body>
<main class="figure-stage">
  <div class="panel-grid">
    {panels}
  </div>
</main>
<div class="source-note">{html.escape(source_note)}</div>
</body>
</html>
"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    html_text = build_html(DEFAULT_UV_ZIP)
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(OUT_HTML)
    print(OUT_META)


if __name__ == "__main__":
    main()
