from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont, JpegImagePlugin  # noqa: F401


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)

FILES = {
    "initial": DATA / "phase1_initial_final_analysis_334.xlsx",
    "after_ga_qd": DATA / "phase2_qd_final_analysis_516.xlsx",
    "after_bo": DATA / "phase2_bo_final_analysis_735.xlsx",
}

PRODUCTS = ["P0", "P7", "P9"]
SANEKY_COLUMNS = ["C", "D", "E", "F", "G", "H", "I", "J"]
SANKY_COLUMNS = SANEKY_COLUMNS
COLUMN_TITLES = {
    "C": "Photocatalyst",
    "D": "Solvent",
    "E": "Additive",
    "F": "Base",
    "G": "Oxidant",
    "H": "Nickel salt",
    "I": "MOF",
    "J": "Ligand",
}

SHORT_LABELS = {
    "C0": "C0 blank",
    "C1": "C1 MK",
    "C2": "C2 F-MBP",
    "C3": "C3 ITX",
    "C4": "C4 DEABP",
    "C5": "C5 Mes-Acr",
    "C6": "C6 TPPy",
    "C7": "C7 CuCl2",
    "C8": "C8 FeCl3",
    "D1": "D1 DMA",
    "D2": "D2 DMSO",
    "D3": "D3 MeCN",
    "E0": "E0 blank",
    "E1": "E1 DABCO",
    "E2": "E2 Quin",
    "E3": "E3 Et3N",
    "E4": "E4 LiCl",
    "F0": "F0 blank",
    "F1": "F1 K2HPO4",
    "F2": "F2 K2CO3",
    "F3": "F3 Na2CO3",
    "G0": "G0 blank",
    "G1": "G1 PhI(OAc)2",
    "H0": "H0 blank",
    "H1": "H1 Ni(acac)2",
    "H2": "H2 NiBr2",
    "H3": "H3 NiBr2.glyme",
    "I0": "I0 blank",
    "I1": "I1 bpy-UiO-67",
    "I2": "I2 Al-MOF-253",
    "I3": "I3 MOF-808",
    "J0": "J0 blank",
    "J1": "J1 4-OH-py",
    "J2": "J2 4-NH2-py",
    "J3": "J3 4-CN-py",
    "J4": "J4 4-CHO-py",
    "J5": "J5 4-MeO-py",
    "J6": "J6 4-CONH2-py",
    "J7": "J7 4-Ac-py",
    "J8": "J8 3-F-py",
}

PRODUCT_COLORS = {
    "P0": "#2D9CDB",
    "P7": "#F2994A",
    "P9": "#C44E52",
    "No P0/P7/P9": "#CFCFCF",
}

COLUMN_COLORS = {
    "C": "#C7373F",
    "D": "#D97722",
    "E": "#B89400",
    "F": "#4B9444",
    "G": "#0C8F8B",
    "H": "#2F6FB0",
    "I": "#6254B2",
    "J": "#8E44AD",
}

STAGE_LABELS = {
    "initial": "Initial",
    "after_ga_qd": "After GA/QD",
    "after_bo": "After BO",
    "ga_additions": "GA additions",
    "bo_additions": "BO additions",
}


@dataclass
class NodeBox:
    x: float
    y0: float
    y1: float
    count: int


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def rgba(value: str, alpha: float) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(value)
    return r, g, b, int(round(alpha * 255))


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path(r"C:\Windows\Fonts\arialbd.ttf") if bold else Path(r"C:\Windows\Fonts\arial.ttf"),
        Path(r"C:\Windows\Fonts\calibrib.ttf") if bold else Path(r"C:\Windows\Fonts\calibri.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def norm_code(value) -> str:
    if pd.isna(value):
        return ""
    return str(value).strip()


def read_table(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path).dropna(how="all").reset_index(drop=True)
    df.columns = [str(col).strip() for col in df.columns]
    for product in PRODUCTS:
        if product not in df.columns:
            df[product] = np.nan
    return df


def load_tables() -> dict[str, pd.DataFrame]:
    tables = {name: read_table(path) for name, path in FILES.items()}
    if len(tables["initial"]) != 334:
        raise ValueError(f"Initial table should have 334 rows, found {len(tables['initial'])}.")
    if len(tables["after_ga_qd"]) != 516:
        raise ValueError(f"GA/QD table should have 516 rows, found {len(tables['after_ga_qd'])}.")
    if len(tables["after_bo"]) != 735:
        raise ValueError(f"BO/final table should have 735 rows, found {len(tables['after_bo'])}.")
    tables["ga_additions"] = tables["after_ga_qd"].iloc[334:].copy().reset_index(drop=True)
    tables["bo_additions"] = tables["after_bo"].iloc[516:].copy().reset_index(drop=True)
    return tables


def selected_product_values(df: pd.DataFrame) -> pd.DataFrame:
    return df[PRODUCTS].apply(pd.to_numeric, errors="coerce").fillna(0)


def dominant_product(row: pd.Series) -> str:
    values = pd.to_numeric(row[PRODUCTS], errors="coerce").fillna(0)
    best = values.max()
    if best <= 0:
        return "No P0/P7/P9"
    return str(values.idxmax())


def add_dominant_product(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["dominant_P0_P7_P9"] = out.apply(dominant_product, axis=1)
    return out


def build_stage_stats(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for stage in ["initial", "after_ga_qd", "after_bo", "ga_additions", "bo_additions"]:
        df = tables[stage]
        for product in PRODUCTS:
            values = pd.to_numeric(df[product], errors="coerce")
            positive = values[values > 0]
            rows.append(
                {
                    "stage": stage,
                    "stage_label": STAGE_LABELS[stage],
                    "rows": len(df),
                    "product": product,
                    "positive_count": int((values > 0).sum()),
                    "formation_percent": float((values > 0).mean() * 100),
                    "max_yield_percent": float(values.max(skipna=True) * 100) if values.notna().any() else np.nan,
                    "mean_positive_yield_percent": float(positive.mean() * 100) if len(positive) else np.nan,
                    "median_positive_yield_percent": float(positive.median() * 100) if len(positive) else np.nan,
                }
            )
    return pd.DataFrame(rows)


def build_dominant_fraction(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    categories = PRODUCTS + ["No P0/P7/P9"]
    for stage in ["initial", "after_ga_qd", "after_bo", "ga_additions", "bo_additions"]:
        df = add_dominant_product(tables[stage])
        counts = df["dominant_P0_P7_P9"].value_counts().to_dict()
        for category in categories:
            count = int(counts.get(category, 0))
            rows.append(
                {
                    "stage": stage,
                    "stage_label": STAGE_LABELS[stage],
                    "dominant_product": category,
                    "count": count,
                    "fraction_percent": count / len(df) * 100 if len(df) else np.nan,
                    "rows": len(df),
                }
            )
    return pd.DataFrame(rows)


def bezier_points(x0: float, y0: float, x1: float, y1: float, steps: int = 32) -> list[tuple[float, float]]:
    c = (x1 - x0) * 0.5
    points = []
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 3 * x0 + 3 * (1 - t) ** 2 * t * (x0 + c) + 3 * (1 - t) * t**2 * (x1 - c) + t**3 * x1
        y = (1 - t) ** 3 * y0 + 3 * (1 - t) ** 2 * t * y0 + 3 * (1 - t) * t**2 * y1 + t**3 * y1
        points.append((x, y))
    return points


def sankey_layout(df: pd.DataFrame, width: int, height: int) -> tuple[dict[tuple[str, str], NodeBox], list[dict]]:
    total = len(df)
    left, right = 190, width - 620
    top, bottom = 210, height - 210
    node_w = 26
    gap = 10
    x_positions = np.linspace(left, right, len(SANKY_COLUMNS))
    node_boxes: dict[tuple[str, str], NodeBox] = {}

    for col, x in zip(SANKY_COLUMNS, x_positions):
        counts = df[col].map(norm_code).value_counts()
        ordered = sorted(counts.index, key=lambda code: (-counts[code], code))
        usable = bottom - top - gap * max(0, len(ordered) - 1)
        scale = usable / total
        y = top
        for code in ordered:
            h = max(2, counts[code] * scale)
            node_boxes[(col, code)] = NodeBox(float(x), y, y + h, int(counts[code]))
            y += h + gap

    edges = []
    for i in range(len(SANKY_COLUMNS) - 1):
        source_col = SANKY_COLUMNS[i]
        target_col = SANKY_COLUMNS[i + 1]
        grouped = (
            df.groupby([source_col, target_col], dropna=False)
            .size()
            .reset_index(name="count")
        )
        grouped[source_col] = grouped[source_col].map(norm_code)
        grouped[target_col] = grouped[target_col].map(norm_code)
        grouped = grouped.sort_values([source_col, target_col]).reset_index(drop=True)

        source_offsets: dict[tuple[str, str], float] = {}
        target_offsets: dict[tuple[str, str], float] = {}
        for _, row in grouped.iterrows():
            source_code = row[source_col]
            target_code = row[target_col]
            count = int(row["count"])
            source_box = node_boxes[(source_col, source_code)]
            target_box = node_boxes[(target_col, target_code)]
            source_key = (source_col, source_code)
            target_key = (target_col, target_code)
            source_scale = (source_box.y1 - source_box.y0) / source_box.count
            target_scale = (target_box.y1 - target_box.y0) / target_box.count
            source_mid = source_box.y0 + source_offsets.get(source_key, 0) + count * source_scale / 2
            target_mid = target_box.y0 + target_offsets.get(target_key, 0) + count * target_scale / 2
            source_offsets[source_key] = source_offsets.get(source_key, 0) + count * source_scale
            target_offsets[target_key] = target_offsets.get(target_key, 0) + count * target_scale
            edges.append(
                {
                    "source_column": source_col,
                    "target_column": target_col,
                    "source_code": source_code,
                    "target_code": target_code,
                    "link_column": source_col,
                    "count": count,
                    "x0": source_box.x + node_w / 2,
                    "y0": source_mid,
                    "x1": target_box.x - node_w / 2,
                    "y1": target_mid,
                    "width": max(1.5, count * source_scale),
                }
            )
    return node_boxes, edges


def save_pdf(image: Image.Image, path: Path) -> None:
    try:
        image.convert("RGB").save(path, resolution=600)
    except Exception:
        return


def draw_sankey_png(df: pd.DataFrame) -> Path:
    width, height = 3600, 1900
    node_boxes, edges = sankey_layout(df, width, height)
    image = Image.new("RGB", (width, height), "white")
    overlay = Image.new("RGBA", (width, height), (255, 255, 255, 0))
    draw = ImageDraw.Draw(image)
    odraw = ImageDraw.Draw(overlay)

    title_font = font(74, bold=True)
    header_font = font(42, bold=True)
    label_font = font(30)
    small_font = font(27)

    draw.text((120, 72), "Initial random sampling condition flow", fill=(0, 0, 0), font=title_font)
    draw.text((120, 150), "C-J reagent dimensions; link width = experiment count, OY ignored", fill=(75, 75, 75), font=label_font)

    for edge in sorted(edges, key=lambda item: item["width"], reverse=True):
        color = rgba(COLUMN_COLORS[edge["link_column"]], 0.30)
        points = bezier_points(edge["x0"], edge["y0"], edge["x1"], edge["y1"])
        odraw.line(points, fill=color, width=max(1, int(round(edge["width"]))), joint="curve")
    image = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(image)

    node_w = 26
    for (col, code), box in node_boxes.items():
        draw.rounded_rectangle((box.x - node_w / 2, box.y0, box.x + node_w / 2, box.y1), radius=5, fill=hex_to_rgb(COLUMN_COLORS[col]), outline=(0, 0, 0), width=2)
        text = SHORT_LABELS.get(code, code)
        y = (box.y0 + box.y1) / 2 - 17
        draw.text((box.x + 20, y), f"{text} ({box.count})", fill=(0, 0, 0), font=small_font)

    for col in SANKY_COLUMNS:
        xs = [box.x for key, box in node_boxes.items() if key[0] == col]
        if not xs:
            continue
        x = xs[0]
        title = COLUMN_TITLES[col]
        bbox = draw.textbbox((0, 0), title, font=header_font)
        draw.text((x - (bbox[2] - bbox[0]) / 2, 186), title, fill=(0, 0, 0), font=header_font)

    legend_x, legend_y = 120, height - 130
    for idx, col in enumerate(SANKY_COLUMNS):
        x = legend_x + idx * 410
        draw.rounded_rectangle((x, legend_y, x + 62, legend_y + 32), radius=7, fill=hex_to_rgb(COLUMN_COLORS[col]), outline=(0, 0, 0), width=2)
        draw.text((x + 78, legend_y - 2), f"{col}: {COLUMN_TITLES[col]}", fill=(0, 0, 0), font=small_font)

    path = OUT / "figure4A_initial_sankey.png"
    image.save(path)
    save_pdf(image, OUT / "figure4A_initial_sankey.pdf")
    return path


def draw_sankey_svg(df: pd.DataFrame) -> Path:
    width, height = 3600, 1900
    node_boxes, edges = sankey_layout(df, width, height)
    node_w = 26
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#000}.bold{font-weight:700}</style>',
        '<text class="bold" x="120" y="128" font-size="74">Initial random sampling condition flow</text>',
        '<text x="120" y="183" font-size="30" fill="#4b4b4b">C-J reagent dimensions; link width = experiment count, OY ignored</text>',
    ]
    for edge in sorted(edges, key=lambda item: item["width"], reverse=True):
        points = bezier_points(edge["x0"], edge["y0"], edge["x1"], edge["y1"], steps=1)
        x0, y0 = points[0]
        x1, y1 = points[-1]
        c = (x1 - x0) * 0.5
        opacity = 0.30
        parts.append(
            f'<path d="M{x0:.2f},{y0:.2f} C{x0 + c:.2f},{y0:.2f} {x1 - c:.2f},{y1:.2f} {x1:.2f},{y1:.2f}" '
            f'fill="none" stroke="{COLUMN_COLORS[edge["link_column"]]}" stroke-opacity="{opacity}" '
            f'stroke-width="{edge["width"]:.2f}" stroke-linecap="round"/>'
        )
    for (col, code), box in node_boxes.items():
        parts.append(
            f'<rect x="{box.x - node_w / 2:.2f}" y="{box.y0:.2f}" width="{node_w}" height="{box.y1 - box.y0:.2f}" '
            f'rx="5" fill="{COLUMN_COLORS[col]}" stroke="#000" stroke-width="2"/>'
        )
        parts.append(
            f'<text x="{box.x + 20:.2f}" y="{(box.y0 + box.y1) / 2 + 10:.2f}" font-size="27">{escape(SHORT_LABELS.get(code, code))} ({box.count})</text>'
        )
    for col in SANKY_COLUMNS:
        xs = [box.x for key, box in node_boxes.items() if key[0] == col]
        if xs:
            parts.append(f'<text class="bold" x="{xs[0]:.2f}" y="186" font-size="42" text-anchor="middle">{escape(COLUMN_TITLES[col])}</text>')
    legend_x, legend_y = 120, height - 130
    for idx, col in enumerate(SANKY_COLUMNS):
        x = legend_x + idx * 410
        parts.append(f'<rect x="{x}" y="{legend_y}" width="62" height="32" rx="7" fill="{COLUMN_COLORS[col]}" stroke="#000" stroke-width="2"/>')
        parts.append(f'<text x="{x + 78}" y="{legend_y + 25}" font-size="27">{escape(col + ": " + COLUMN_TITLES[col])}</text>')
    parts.append("</svg>")
    path = OUT / "figure4A_initial_sankey.svg"
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def draw_overlay_comparison_png(stats: pd.DataFrame, base_stage: str, new_stage: str, stem: str) -> Path:
    width, height = 3100, 1180
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)

    title_font = font(54, bold=True)
    axis_font = font(32, bold=True)
    label_font = font(34, bold=True)
    small_font = font(28, bold=True)

    base_label = STAGE_LABELS[base_stage]
    new_label = STAGE_LABELS[new_stage]
    draw.text((115, 70), f"{base_label} vs {new_label}: P0/P7/P9", fill=(0, 0, 0), font=title_font)
    draw.text((115, 128), "Gray background = earlier stage; blue overlay = later stage", fill=(75, 75, 75), font=small_font)

    panels = [
        ("formation_percent", "Formation Percentage (%)", 100, 120, 1420),
        ("max_yield_percent", "Highest Yield (%)", 100, 1730, 3030),
    ]
    y_positions = [330, 540, 750]
    bar_h_bg = 88
    bar_h_fg = 46
    rows = stats[stats["stage"].isin([base_stage, new_stage])].copy()

    for metric, xlabel, xmax, x0, x1 in panels:
        panel_title = "Product formation fraction" if metric == "formation_percent" else "Maximum yield"
        draw.text((x0, 228), panel_title, fill=(0, 0, 0), font=label_font)
        axis_y = 920
        draw.line((x0, axis_y, x1, axis_y), fill=(0, 0, 0), width=4)
        for tick in [0, 25, 50, 75, 100]:
            x = x0 + (x1 - x0) * tick / xmax
            draw.line((x, axis_y, x, axis_y + 18), fill=(0, 0, 0), width=3)
            draw.text((x - 18, axis_y + 28), str(tick), fill=(0, 0, 0), font=axis_font)
            if tick:
                draw.line((x, 300, x, axis_y), fill=(235, 235, 235), width=2)
        draw.text((x0 + 385, 1030), xlabel, fill=(0, 0, 0), font=axis_font)

        for y, product in zip(y_positions, PRODUCTS):
            base_val = float(rows[(rows["stage"] == base_stage) & (rows["product"] == product)][metric].iloc[0])
            new_val = float(rows[(rows["stage"] == new_stage) & (rows["product"] == product)][metric].iloc[0])
            if metric == "formation_percent":
                base_count = int(rows[(rows["stage"] == base_stage) & (rows["product"] == product)]["positive_count"].iloc[0])
                base_rows = int(rows[(rows["stage"] == base_stage) & (rows["product"] == product)]["rows"].iloc[0])
                new_count = int(rows[(rows["stage"] == new_stage) & (rows["product"] == product)]["positive_count"].iloc[0])
                new_rows = int(rows[(rows["stage"] == new_stage) & (rows["product"] == product)]["rows"].iloc[0])
                value_label = f"{new_val:.1f}% ({new_count}/{new_rows})"
                base_value_label = f"{base_val:.1f}% ({base_count}/{base_rows})"
            else:
                value_label = f"{new_val:.1f}%"
                base_value_label = f"{base_val:.1f}%"

            if metric == "formation_percent":
                draw.text((45, y + 7), product, fill=(0, 0, 0), font=label_font)
            x_base = x0 + (x1 - x0) * base_val / xmax
            x_new = x0 + (x1 - x0) * new_val / xmax
            draw.rounded_rectangle((x0, y, x_base, y + bar_h_bg), radius=7, fill=(210, 210, 210), outline=(0, 0, 0), width=2)
            draw.rounded_rectangle((x0, y + 21, x_new, y + 21 + bar_h_fg), radius=6, fill=(102, 184, 224), outline=(0, 0, 0), width=2)
            draw.text((min(x_new + 18, x1 - 205), y + 26), value_label, fill=(0, 0, 0), font=small_font)
            if abs(base_val - new_val) > 0.05:
                draw.text((min(x_base + 18, x1 - 205), y - 33), base_value_label, fill=(80, 80, 80), font=small_font)

    legend_x, legend_y = 930, height - 82
    draw.rounded_rectangle((legend_x, legend_y, legend_x + 62, legend_y + 32), radius=7, fill=(210, 210, 210), outline=(0, 0, 0), width=2)
    draw.text((legend_x + 80, legend_y - 2), base_label, fill=(0, 0, 0), font=axis_font)
    draw.rounded_rectangle((legend_x + 420, legend_y, legend_x + 482, legend_y + 32), radius=7, fill=(102, 184, 224), outline=(0, 0, 0), width=2)
    draw.text((legend_x + 500, legend_y - 2), new_label, fill=(0, 0, 0), font=axis_font)

    path = OUT / f"{stem}.png"
    image.save(path)
    save_pdf(image, OUT / f"{stem}.pdf")
    return path


def draw_overlay_comparison_svg(stats: pd.DataFrame, base_stage: str, new_stage: str, stem: str) -> Path:
    width, height = 3100, 1180
    base_label = STAGE_LABELS[base_stage]
    new_label = STAGE_LABELS[new_stage]
    rows = stats[stats["stage"].isin([base_stage, new_stage])].copy()
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#000}.bold{font-weight:700}</style>',
        f'<text class="bold" x="115" y="122" font-size="54">{escape(base_label)} vs {escape(new_label)}: P0/P7/P9</text>',
        '<text class="bold" x="115" y="166" font-size="28" fill="#4b4b4b">Gray background = earlier stage; blue overlay = later stage</text>',
    ]
    panels = [
        ("formation_percent", "Formation Percentage (%)", 100, 120, 1420),
        ("max_yield_percent", "Highest Yield (%)", 100, 1730, 3030),
    ]
    y_positions = [330, 540, 750]
    bar_h_bg = 88
    bar_h_fg = 46
    for metric, xlabel, xmax, x0, x1 in panels:
        panel_title = "Product formation fraction" if metric == "formation_percent" else "Maximum yield"
        parts.append(f'<text class="bold" x="{x0}" y="228" font-size="34">{escape(panel_title)}</text>')
        axis_y = 920
        parts.append(f'<line x1="{x0}" y1="{axis_y}" x2="{x1}" y2="{axis_y}" stroke="#000" stroke-width="4"/>')
        for tick in [0, 25, 50, 75, 100]:
            x = x0 + (x1 - x0) * tick / xmax
            parts.append(f'<line x1="{x:.2f}" y1="{axis_y}" x2="{x:.2f}" y2="{axis_y + 18}" stroke="#000" stroke-width="3"/>')
            parts.append(f'<text class="bold" x="{x:.2f}" y="{axis_y + 62}" font-size="32" text-anchor="middle">{tick}</text>')
            if tick:
                parts.append(f'<line x1="{x:.2f}" y1="300" x2="{x:.2f}" y2="{axis_y}" stroke="#ebebeb" stroke-width="2"/>')
        parts.append(f'<text class="bold" x="{x0 + 650}" y="1030" font-size="32" text-anchor="middle">{escape(xlabel)}</text>')
        for y, product in zip(y_positions, PRODUCTS):
            base_row = rows[(rows["stage"] == base_stage) & (rows["product"] == product)].iloc[0]
            new_row = rows[(rows["stage"] == new_stage) & (rows["product"] == product)].iloc[0]
            base_val = float(base_row[metric])
            new_val = float(new_row[metric])
            if metric == "formation_percent":
                value_label = f"{new_val:.1f}% ({int(new_row['positive_count'])}/{int(new_row['rows'])})"
                base_value_label = f"{base_val:.1f}% ({int(base_row['positive_count'])}/{int(base_row['rows'])})"
                parts.append(f'<text class="bold" x="45" y="{y + 57}" font-size="34">{product}</text>')
            else:
                value_label = f"{new_val:.1f}%"
                base_value_label = f"{base_val:.1f}%"
            x_base = x0 + (x1 - x0) * base_val / xmax
            x_new = x0 + (x1 - x0) * new_val / xmax
            parts.append(f'<rect x="{x0}" y="{y}" width="{x_base - x0:.2f}" height="{bar_h_bg}" rx="7" fill="#d2d2d2" stroke="#000" stroke-width="2"/>')
            parts.append(f'<rect x="{x0}" y="{y + 21}" width="{x_new - x0:.2f}" height="{bar_h_fg}" rx="6" fill="#66b8e0" stroke="#000" stroke-width="2"/>')
            parts.append(f'<text class="bold" x="{min(x_new + 18, x1 - 205):.2f}" y="{y + 58}" font-size="28">{escape(value_label)}</text>')
            if abs(base_val - new_val) > 0.05:
                parts.append(f'<text class="bold" x="{min(x_base + 18, x1 - 205):.2f}" y="{y - 10}" font-size="28" fill="#505050">{escape(base_value_label)}</text>')
    legend_x, legend_y = 930, height - 82
    parts.append(f'<rect x="{legend_x}" y="{legend_y}" width="62" height="32" rx="7" fill="#d2d2d2" stroke="#000" stroke-width="2"/>')
    parts.append(f'<text class="bold" x="{legend_x + 80}" y="{legend_y + 26}" font-size="32">{escape(base_label)}</text>')
    parts.append(f'<rect x="{legend_x + 420}" y="{legend_y}" width="62" height="32" rx="7" fill="#66b8e0" stroke="#000" stroke-width="2"/>')
    parts.append(f'<text class="bold" x="{legend_x + 500}" y="{legend_y + 26}" font-size="32">{escape(new_label)}</text>')
    parts.append("</svg>")
    path = OUT / f"{stem}.svg"
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def draw_grouped_metric_chart(stats: pd.DataFrame) -> Path:
    cumulative = stats[stats["stage"].isin(["initial", "after_ga_qd", "after_bo"])].copy()
    width, height = 3400, 1600
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    title_font = font(62, bold=True)
    axis_font = font(34)
    label_font = font(38, bold=True)
    text_font = font(30)

    panels = [
        ("formation_percent", "Product-forming experiments (%)", 100, [0, 25, 50, 75, 100], 170, 1530),
        ("max_yield_percent", "Highest observed yield (%)", 100, [0, 25, 50, 75, 100], 1840, 3200),
    ]
    y_top, y_bottom = 230, 1230
    stages = ["initial", "after_ga_qd", "after_bo"]
    bar_w = 80

    draw.text((120, 80), "P0/P7/P9 formation and yield across optimization", fill=(0, 0, 0), font=title_font)
    for metric, title, max_y, ticks, x0, x1 in panels:
        draw.text((x0, 165), title, fill=(0, 0, 0), font=label_font)
        draw.line((x0, y_bottom, x1, y_bottom), fill=(0, 0, 0), width=4)
        draw.line((x0, y_top, x0, y_bottom), fill=(0, 0, 0), width=4)
        for tick in ticks:
            y = y_bottom - (y_bottom - y_top) * tick / max_y
            draw.line((x0 - 12, y, x0, y), fill=(0, 0, 0), width=3)
            draw.text((x0 - 75, y - 18), str(tick), fill=(0, 0, 0), font=axis_font)
            if tick:
                draw.line((x0, y, x1, y), fill=(232, 232, 232), width=2)
        centers = np.linspace(x0 + 240, x1 - 150, len(stages))
        for cx, stage in zip(centers, stages):
            sub = cumulative[cumulative["stage"] == stage].set_index("product")
            for offset_idx, product in enumerate(PRODUCTS):
                val = float(sub.loc[product, metric])
                x = cx + (offset_idx - 1) * (bar_w + 8)
                y = y_bottom - (y_bottom - y_top) * val / max_y
                draw.rounded_rectangle((x, y, x + bar_w, y_bottom), radius=8, fill=hex_to_rgb(PRODUCT_COLORS[product]), outline=(0, 0, 0), width=2)
                draw.text((x - 8, y - 42), f"{val:.1f}", fill=(0, 0, 0), font=text_font)
            label = STAGE_LABELS[stage]
            bbox = draw.textbbox((0, 0), label, font=axis_font)
            draw.text((cx - (bbox[2] - bbox[0]) / 2 + bar_w / 2, y_bottom + 36), label, fill=(0, 0, 0), font=axis_font)

    legend_x, legend_y = 1180, height - 180
    for idx, product in enumerate(PRODUCTS):
        x = legend_x + idx * 280
        draw.rounded_rectangle((x, legend_y, x + 68, legend_y + 34), radius=7, fill=hex_to_rgb(PRODUCT_COLORS[product]), outline=(0, 0, 0), width=2)
        draw.text((x + 86, legend_y - 2), product, fill=(0, 0, 0), font=axis_font)

    path = OUT / "figure4_stage_formation_and_yield.png"
    image.save(path)
    save_pdf(image, OUT / "figure4_stage_formation_and_yield.pdf")
    return path


def draw_grouped_metric_chart_svg(stats: pd.DataFrame) -> Path:
    cumulative = stats[stats["stage"].isin(["initial", "after_ga_qd", "after_bo"])].copy()
    width, height = 3400, 1600
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#000}.bold{font-weight:700}</style>',
        '<text class="bold" x="120" y="128" font-size="62">P0/P7/P9 formation and yield across optimization</text>',
    ]
    panels = [
        ("formation_percent", "Product-forming experiments (%)", 100, [0, 25, 50, 75, 100], 170, 1530),
        ("max_yield_percent", "Highest observed yield (%)", 100, [0, 25, 50, 75, 100], 1840, 3200),
    ]
    y_top, y_bottom = 230, 1230
    stages = ["initial", "after_ga_qd", "after_bo"]
    bar_w = 80
    for metric, title, max_y, ticks, x0, x1 in panels:
        parts.append(f'<text class="bold" x="{x0}" y="165" font-size="38">{escape(title)}</text>')
        parts.append(f'<line x1="{x0}" y1="{y_bottom}" x2="{x1}" y2="{y_bottom}" stroke="#000" stroke-width="4"/>')
        parts.append(f'<line x1="{x0}" y1="{y_top}" x2="{x0}" y2="{y_bottom}" stroke="#000" stroke-width="4"/>')
        for tick in ticks:
            y = y_bottom - (y_bottom - y_top) * tick / max_y
            parts.append(f'<line x1="{x0 - 12}" y1="{y:.2f}" x2="{x0}" y2="{y:.2f}" stroke="#000" stroke-width="3"/>')
            parts.append(f'<text x="{x0 - 32}" y="{y + 12:.2f}" font-size="34" text-anchor="end">{tick}</text>')
            if tick:
                parts.append(f'<line x1="{x0}" y1="{y:.2f}" x2="{x1}" y2="{y:.2f}" stroke="#e8e8e8" stroke-width="2"/>')
        centers = np.linspace(x0 + 240, x1 - 150, len(stages))
        for cx, stage in zip(centers, stages):
            sub = cumulative[cumulative["stage"] == stage].set_index("product")
            for offset_idx, product in enumerate(PRODUCTS):
                val = float(sub.loc[product, metric])
                x = cx + (offset_idx - 1) * (bar_w + 8)
                y = y_bottom - (y_bottom - y_top) * val / max_y
                parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{bar_w}" height="{y_bottom - y:.2f}" rx="8" fill="{PRODUCT_COLORS[product]}" stroke="#000" stroke-width="2"/>')
                parts.append(f'<text x="{x + bar_w / 2:.2f}" y="{y - 12:.2f}" font-size="30" text-anchor="middle">{val:.1f}</text>')
            parts.append(f'<text x="{cx + bar_w / 2:.2f}" y="{y_bottom + 70}" font-size="34" text-anchor="middle">{escape(STAGE_LABELS[stage])}</text>')
    legend_x, legend_y = 1180, height - 180
    for idx, product in enumerate(PRODUCTS):
        x = legend_x + idx * 280
        parts.append(f'<rect x="{x}" y="{legend_y}" width="68" height="34" rx="7" fill="{PRODUCT_COLORS[product]}" stroke="#000" stroke-width="2"/>')
        parts.append(f'<text x="{x + 86}" y="{legend_y + 27}" font-size="34">{product}</text>')
    parts.append("</svg>")
    path = OUT / "figure4_stage_formation_and_yield.svg"
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def draw_dominant_fraction_chart(fractions: pd.DataFrame) -> Path:
    cumulative = fractions[fractions["stage"].isin(["initial", "after_ga_qd", "after_bo"])].copy()
    width, height = 2200, 1500
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    title_font = font(58, bold=True)
    axis_font = font(34)
    label_font = font(36, bold=True)
    text_font = font(30)

    draw.text((120, 80), "Dominant product fraction", fill=(0, 0, 0), font=title_font)
    draw.text((120, 142), "Each experiment assigned to the largest P0/P7/P9 signal", fill=(75, 75, 75), font=text_font)
    x0, x1 = 300, 1680
    y_top, y_bottom = 245, 1180
    draw.line((x0, y_top, x0, y_bottom), fill=(0, 0, 0), width=4)
    draw.line((x0, y_bottom, x1, y_bottom), fill=(0, 0, 0), width=4)
    for tick in [0, 25, 50, 75, 100]:
        y = y_bottom - (y_bottom - y_top) * tick / 100
        draw.line((x0 - 12, y, x0, y), fill=(0, 0, 0), width=3)
        draw.text((x0 - 78, y - 18), str(tick), fill=(0, 0, 0), font=axis_font)
        if tick:
            draw.line((x0, y, x1, y), fill=(232, 232, 232), width=2)
    centers = np.linspace(x0 + 250, x1 - 250, 3)
    stages = ["initial", "after_ga_qd", "after_bo"]
    categories = ["P0", "P7", "P9", "No P0/P7/P9"]
    bar_w = 230
    for cx, stage in zip(centers, stages):
        sub = cumulative[cumulative["stage"] == stage].set_index("dominant_product")
        y_current = y_bottom
        for category in categories:
            val = float(sub.loc[category, "fraction_percent"])
            h = (y_bottom - y_top) * val / 100
            y_next = y_current - h
            draw.rectangle((cx - bar_w / 2, y_next, cx + bar_w / 2, y_current), fill=hex_to_rgb(PRODUCT_COLORS[category]), outline=(0, 0, 0), width=2)
            if h > 45:
                draw.text((cx - bar_w / 2 + 18, y_next + h / 2 - 16), f"{val:.1f}%", fill=(0, 0, 0), font=text_font)
            y_current = y_next
        label = STAGE_LABELS[stage]
        bbox = draw.textbbox((0, 0), label, font=axis_font)
        draw.text((cx - (bbox[2] - bbox[0]) / 2, y_bottom + 42), label, fill=(0, 0, 0), font=axis_font)
    legend_x, legend_y = 1740, 360
    for idx, category in enumerate(categories):
        y = legend_y + idx * 86
        draw.rounded_rectangle((legend_x, y, legend_x + 64, y + 34), radius=7, fill=hex_to_rgb(PRODUCT_COLORS[category]), outline=(0, 0, 0), width=2)
        draw.text((legend_x + 82, y - 2), category, fill=(0, 0, 0), font=axis_font)
    path = OUT / "figure4_product_formation_fraction.png"
    image.save(path)
    save_pdf(image, OUT / "figure4_product_formation_fraction.pdf")
    return path


def draw_dominant_fraction_chart_svg(fractions: pd.DataFrame) -> Path:
    cumulative = fractions[fractions["stage"].isin(["initial", "after_ga_qd", "after_bo"])].copy()
    width, height = 2200, 1500
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#000}.bold{font-weight:700}</style>',
        '<text class="bold" x="120" y="130" font-size="58">Dominant product fraction</text>',
        '<text x="120" y="175" font-size="30" fill="#4b4b4b">Each experiment assigned to the largest P0/P7/P9 signal</text>',
    ]
    x0, x1 = 300, 1680
    y_top, y_bottom = 245, 1180
    parts.append(f'<line x1="{x0}" y1="{y_top}" x2="{x0}" y2="{y_bottom}" stroke="#000" stroke-width="4"/>')
    parts.append(f'<line x1="{x0}" y1="{y_bottom}" x2="{x1}" y2="{y_bottom}" stroke="#000" stroke-width="4"/>')
    for tick in [0, 25, 50, 75, 100]:
        y = y_bottom - (y_bottom - y_top) * tick / 100
        parts.append(f'<line x1="{x0 - 12}" y1="{y:.2f}" x2="{x0}" y2="{y:.2f}" stroke="#000" stroke-width="3"/>')
        parts.append(f'<text x="{x0 - 30}" y="{y + 12:.2f}" font-size="34" text-anchor="end">{tick}</text>')
        if tick:
            parts.append(f'<line x1="{x0}" y1="{y:.2f}" x2="{x1}" y2="{y:.2f}" stroke="#e8e8e8" stroke-width="2"/>')
    centers = np.linspace(x0 + 250, x1 - 250, 3)
    stages = ["initial", "after_ga_qd", "after_bo"]
    categories = ["P0", "P7", "P9", "No P0/P7/P9"]
    bar_w = 230
    for cx, stage in zip(centers, stages):
        sub = cumulative[cumulative["stage"] == stage].set_index("dominant_product")
        y_current = y_bottom
        for category in categories:
            val = float(sub.loc[category, "fraction_percent"])
            h = (y_bottom - y_top) * val / 100
            y_next = y_current - h
            parts.append(f'<rect x="{cx - bar_w / 2:.2f}" y="{y_next:.2f}" width="{bar_w}" height="{h:.2f}" fill="{PRODUCT_COLORS[category]}" stroke="#000" stroke-width="2"/>')
            if h > 45:
                parts.append(f'<text x="{cx - bar_w / 2 + 18:.2f}" y="{y_next + h / 2 + 10:.2f}" font-size="30">{val:.1f}%</text>')
            y_current = y_next
        parts.append(f'<text x="{cx:.2f}" y="{y_bottom + 75}" font-size="34" text-anchor="middle">{escape(STAGE_LABELS[stage])}</text>')
    legend_x, legend_y = 1740, 360
    for idx, category in enumerate(categories):
        y = legend_y + idx * 86
        parts.append(f'<rect x="{legend_x}" y="{y}" width="64" height="34" rx="7" fill="{PRODUCT_COLORS[category]}" stroke="#000" stroke-width="2"/>')
        parts.append(f'<text x="{legend_x + 82}" y="{y + 27}" font-size="34">{escape(category)}</text>')
    parts.append("</svg>")
    path = OUT / "figure4_product_formation_fraction.svg"
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def combine_pngs(paths: list[Path]) -> Path:
    images = [Image.open(path).convert("RGB") for path in paths]
    target_w = 5200
    gap = 70
    scaled = []
    for image in images:
        scale = target_w / image.width
        scaled.append(image.resize((target_w, int(image.height * scale))))
    width = target_w
    height = sum(image.height for image in scaled) + gap * (len(scaled) - 1)
    canvas = Image.new("RGB", (width, height), "white")
    y = 0
    for image in scaled:
        canvas.paste(image, (0, y))
        y += image.height + gap
    path = OUT / "figure4_upper_redraw_combined.png"
    canvas.save(path)
    save_pdf(canvas, OUT / "figure4_upper_redraw_combined.pdf")
    return path


def write_combined_svg(svg_paths: list[Path]) -> Path:
    widths = []
    heights = []
    bodies = []
    for path in svg_paths:
        text = path.read_text(encoding="utf-8")
        width = int(text.split('width="', 1)[1].split('"', 1)[0])
        height = int(text.split('height="', 1)[1].split('"', 1)[0])
        body = text.split(">", 1)[1].rsplit("</svg>", 1)[0]
        widths.append(width)
        heights.append(height)
        bodies.append(body)
    target_w = 5200
    gap = 100
    total_h = 0
    groups = []
    for width, height, body in zip(widths, heights, bodies):
        scale = target_w / width
        groups.append((total_h, scale, body))
        total_h += height * scale + gap
    total_h -= gap
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{target_w}" height="{total_h:.0f}" viewBox="0 0 {target_w} {total_h:.0f}">',
        '<rect width="100%" height="100%" fill="white"/>',
    ]
    for y, scale, body in groups:
        parts.append(f'<g transform="translate(0,{y:.2f}) scale({scale:.8f})">{body}</g>')
    parts.append("</svg>")
    path = OUT / "figure4_upper_redraw_combined.svg"
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def write_report(stats: pd.DataFrame, outputs: list[Path]) -> None:
    lines = ["# Figure 4 Upper-Panel Redraw Summary", ""]
    lines.append("Scope: regenerate the upper analytical parts of Figure 4 from the current canonical data.")
    lines.append("Bottom SHAP/optimized-condition panels from `Figure4_v4.svg` are not redrawn here.")
    lines.append("Legacy plotting code consulted: `Figures/MLData/random sampling/sankey.ipynb`.")
    lines.append("")
    lines.append("## Plotting Style Matched From Legacy Notebook")
    lines.append("")
    lines.append("- Sankey: columns `C-J`, `OY` ignored, link width = transition count, node/link color follows reagent dimension.")
    lines.append("- Product charts: horizontal overlay bars, gray = earlier stage, blue = later stage.")
    lines.append("- Formation percentage uses non-empty product cells. For P0/P7/P9 in the current canonical tables, non-empty and `>0` give identical counts.")
    lines.append("")
    lines.append("## Cumulative Checkpoints")
    lines.append("")
    for stage in ["initial", "after_ga_qd", "after_bo"]:
        sub = stats[stats["stage"] == stage]
        lines.append(f"### {STAGE_LABELS[stage]}")
        for _, row in sub.iterrows():
            lines.append(
                f"- {row['product']}: formation `{int(row['positive_count'])}/{int(row['rows'])}` "
                f"({row['formation_percent']:.1f}%), max yield `{row['max_yield_percent']:.1f}%`, "
                f"mean positive yield `{row['mean_positive_yield_percent']:.1f}%`."
            )
        lines.append("")
    lines.append("## Incremental Rows")
    lines.append("")
    for stage in ["ga_additions", "bo_additions"]:
        sub = stats[stats["stage"] == stage]
        lines.append(f"### {STAGE_LABELS[stage]}")
        for _, row in sub.iterrows():
            lines.append(
                f"- {row['product']}: formation `{int(row['positive_count'])}/{int(row['rows'])}` "
                f"({row['formation_percent']:.1f}%), max yield `{row['max_yield_percent']:.1f}%`."
            )
        lines.append("")
    lines.append("## Outputs")
    lines.append("")
    for path in outputs:
        lines.append(f"- `output/{path.name}`")
    (OUT / "figure4_upper_panels_redraw_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    tables = load_tables()
    stats = build_stage_stats(tables)
    stats.to_csv(OUT / "figure4_stage_product_stats_P0_P7_P9.csv", index=False)

    initial = tables["initial"]
    nodes, edges = sankey_layout(initial, 3600, 1900)
    pd.DataFrame(
        [
            {
                "column": col,
                "code": code,
                "label": SHORT_LABELS.get(code, code),
                "count": box.count,
                "x": box.x,
                "y0": box.y0,
                "y1": box.y1,
            }
            for (col, code), box in nodes.items()
        ]
    ).to_csv(OUT / "figure4_initial_sankey_nodes.csv", index=False)
    pd.DataFrame(edges).drop(columns=["x0", "y0", "x1", "y1", "width"]).to_csv(
        OUT / "figure4_initial_sankey_edges.csv", index=False
    )

    sankey_png = draw_sankey_png(initial)
    sankey_svg = draw_sankey_svg(initial)
    initial_ga_png = draw_overlay_comparison_png(stats, "initial", "after_ga_qd", "figure4_initial_to_ga_product_overlay")
    initial_ga_svg = draw_overlay_comparison_svg(stats, "initial", "after_ga_qd", "figure4_initial_to_ga_product_overlay")
    ga_bo_png = draw_overlay_comparison_png(stats, "after_ga_qd", "after_bo", "figure4_ga_to_bo_product_overlay")
    ga_bo_svg = draw_overlay_comparison_svg(stats, "after_ga_qd", "after_bo", "figure4_ga_to_bo_product_overlay")
    combined_png = combine_pngs([sankey_png, initial_ga_png, ga_bo_png])
    combined_svg = write_combined_svg([sankey_svg, initial_ga_svg, ga_bo_svg])

    outputs = [
        sankey_png,
        sankey_svg,
        OUT / "figure4A_initial_sankey.pdf",
        initial_ga_png,
        initial_ga_svg,
        OUT / "figure4_initial_to_ga_product_overlay.pdf",
        ga_bo_png,
        ga_bo_svg,
        OUT / "figure4_ga_to_bo_product_overlay.pdf",
        combined_png,
        combined_svg,
        OUT / "figure4_upper_redraw_combined.pdf",
        OUT / "figure4_stage_product_stats_P0_P7_P9.csv",
        OUT / "figure4_initial_sankey_nodes.csv",
        OUT / "figure4_initial_sankey_edges.csv",
    ]
    write_report(stats, outputs)
    print("Figure 4 upper-panel redraw complete.")
    print(OUT / "figure4_upper_panels_redraw_summary.md")


if __name__ == "__main__":
    main()
