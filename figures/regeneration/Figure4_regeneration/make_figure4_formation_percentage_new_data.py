from __future__ import annotations

from html import escape
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)

FILES = {
    "initial": DATA / "phase1_initial_final_analysis_334.xlsx",
    "after_ga_qd": DATA / "phase2_qd_final_analysis_516.xlsx",
    "after_bo": DATA / "phase2_bo_final_analysis_735.xlsx",
}

STAGE_LABELS = {
    "initial": "Initial",
    "after_ga_qd": "After GA/QD",
    "after_bo": "After BO",
    "ga_additions": "GA additions",
    "bo_additions": "BO additions",
}

PRODUCTS = ["P0", "P7", "P9"]

OUT_CSV = OUT / "figure4_formation_percentage_new_data.csv"
OUT_PNG = OUT / "figure4_formation_percentage_overlay_new_data.png"
OUT_SVG = OUT / "figure4_formation_percentage_overlay_new_data.svg"
OUT_PDF = OUT / "figure4_formation_percentage_overlay_new_data.pdf"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path(r"C:\Windows\Fonts\arialbd.ttf") if bold else Path(r"C:\Windows\Fonts\arial.ttf"),
        Path(r"C:\Windows\Fonts\calibrib.ttf") if bold else Path(r"C:\Windows\Fonts\calibri.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def read_table(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name="Sheet1").dropna(how="all").reset_index(drop=True)
    df.columns = [str(col).strip() for col in df.columns]
    missing = [product for product in PRODUCTS if product not in df.columns]
    if missing:
        raise ValueError(f"{path} is missing product columns: {missing}")
    return df


def load_tables() -> dict[str, pd.DataFrame]:
    tables = {name: read_table(path) for name, path in FILES.items()}
    expected_rows = {"initial": 334, "after_ga_qd": 516, "after_bo": 735}
    for name, expected in expected_rows.items():
        actual = len(tables[name])
        if actual != expected:
            raise ValueError(f"{name} should have {expected} rows, found {actual}")
    tables["ga_additions"] = tables["after_ga_qd"].iloc[334:].reset_index(drop=True)
    tables["bo_additions"] = tables["after_bo"].iloc[516:].reset_index(drop=True)
    return tables


def build_stats(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for stage in ["initial", "after_ga_qd", "after_bo", "ga_additions", "bo_additions"]:
        df = tables[stage]
        for product in PRODUCTS:
            values = pd.to_numeric(df[product], errors="coerce")
            non_empty = values.notna()
            positive = values > 0
            rows.append(
                {
                    "stage": stage,
                    "stage_label": STAGE_LABELS[stage],
                    "rows": len(df),
                    "product": product,
                    "legacy_non_empty_count": int(non_empty.sum()),
                    "legacy_non_empty_percent": float(non_empty.mean() * 100),
                    "positive_count": int(positive.sum()),
                    "positive_percent": float(positive.mean() * 100),
                    "zero_count": int((values == 0).sum()),
                    "blank_count": int(values.isna().sum()),
                }
            )
    return pd.DataFrame(rows)


def save_pdf(image: Image.Image, path: Path) -> None:
    image.convert("RGB").save(path, "PDF", resolution=300.0)


def text_center(draw: ImageDraw.ImageDraw, xy: tuple[float, float], text: str, fill, text_font) -> None:
    bbox = draw.textbbox((0, 0), text, font=text_font)
    draw.text((xy[0] - (bbox[2] - bbox[0]) / 2, xy[1] - (bbox[3] - bbox[1]) / 2), text, fill=fill, font=text_font)


def draw_png(stats: pd.DataFrame) -> None:
    width, height = 3600, 1350
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)

    title_font = font(62, bold=True)
    subtitle_font = font(36, bold=True)
    axis_font = font(34, bold=True)
    tick_font = font(32, bold=True)
    label_font = font(30, bold=True)
    small_font = font(26, bold=True)

    draw.text((115, 72), "Product formation percentage: P0/P7/P9", fill=(0, 0, 0), font=title_font)
    draw.text((115, 145), "Gray background = earlier stage; blue overlay = later stage", fill=(72, 72, 72), font=subtitle_font)

    panels = [
        ("initial", "after_ga_qd", "Initial vs After GA/QD", 115, 1680),
        ("after_ga_qd", "after_bo", "After GA/QD vs After BO", 1905, 3470),
    ]
    y_positions = {"P0": 390, "P7": 675, "P9": 960}
    x_ticks = [0, 25, 50, 75, 100]
    gray = (210, 210, 210)
    blue = (101, 184, 224)

    for base_stage, new_stage, panel_title, x0, x1 in panels:
        y_axis = 1115
        x_axis_y = 1135
        plot_top = 300
        draw.text((x0, 255), panel_title, fill=(0, 0, 0), font=subtitle_font)
        draw.line((x0, x_axis_y, x1, x_axis_y), fill=(0, 0, 0), width=5)
        for tick in x_ticks:
            x = x0 + (x1 - x0) * tick / 100
            draw.line((x, x_axis_y, x, x_axis_y + 22), fill=(0, 0, 0), width=4)
            if tick:
                draw.line((x, plot_top, x, x_axis_y), fill=(230, 230, 230), width=2)
            text_center(draw, (x, x_axis_y + 62), str(tick), (0, 0, 0), tick_font)
        text_center(draw, ((x0 + x1) / 2, 1280), "Formation Percentage (%)", (0, 0, 0), axis_font)

        base = stats[stats["stage"] == base_stage].set_index("product")
        new = stats[stats["stage"] == new_stage].set_index("product")
        for product in PRODUCTS:
            y = y_positions[product]
            base_percent = float(base.loc[product, "legacy_non_empty_percent"])
            new_percent = float(new.loc[product, "legacy_non_empty_percent"])
            base_count = int(base.loc[product, "legacy_non_empty_count"])
            new_count = int(new.loc[product, "legacy_non_empty_count"])
            base_rows = int(base.loc[product, "rows"])
            new_rows = int(new.loc[product, "rows"])

            if x0 == panels[0][3]:
                draw.text((x0 - 84, y + 14), product, fill=(0, 0, 0), font=axis_font)

            base_w = (x1 - x0) * base_percent / 100
            new_w = (x1 - x0) * new_percent / 100
            draw.rectangle((x0, y, x0 + base_w, y + 86), fill=gray, outline=(0, 0, 0), width=3)
            draw.rectangle((x0, y + 26, x0 + new_w, y + 78), fill=blue, outline=(0, 0, 0), width=3)

            base_label = f"{base_percent:.1f}% ({base_count}/{base_rows})"
            new_label = f"{new_percent:.1f}% ({new_count}/{new_rows})"
            draw.text((min(x0 + base_w + 18, x1 - 290), y - 35), base_label, fill=(78, 78, 78), font=label_font)
            draw.text((min(x0 + new_w + 18, x1 - 300), y + 38), new_label, fill=(0, 0, 0), font=label_font)

    legend_y = 1234
    legend_x = 1100
    draw.rectangle((legend_x, legend_y, legend_x + 64, legend_y + 36), fill=gray, outline=(0, 0, 0), width=3)
    draw.text((legend_x + 82, legend_y), "Earlier stage", fill=(0, 0, 0), font=small_font)
    draw.rectangle((legend_x + 430, legend_y, legend_x + 494, legend_y + 36), fill=blue, outline=(0, 0, 0), width=3)
    draw.text((legend_x + 512, legend_y), "Later stage", fill=(0, 0, 0), font=small_font)

    image.save(OUT_PNG)
    save_pdf(image, OUT_PDF)


def draw_svg(stats: pd.DataFrame) -> None:
    width, height = 3600, 1350
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#000}.bold{font-weight:700}</style>',
        '<text class="bold" x="115" y="130" font-size="62">Product formation percentage: P0/P7/P9</text>',
        '<text class="bold" x="115" y="190" font-size="36" fill="#484848">Gray background = earlier stage; blue overlay = later stage</text>',
    ]
    panels = [
        ("initial", "after_ga_qd", "Initial vs After GA/QD", 115, 1680),
        ("after_ga_qd", "after_bo", "After GA/QD vs After BO", 1905, 3470),
    ]
    y_positions = {"P0": 390, "P7": 675, "P9": 960}
    gray = "#d2d2d2"
    blue = "#65b8e0"
    for base_stage, new_stage, panel_title, x0, x1 in panels:
        x_axis_y = 1135
        plot_top = 300
        parts.append(f'<text class="bold" x="{x0}" y="255" font-size="36">{escape(panel_title)}</text>')
        parts.append(f'<line x1="{x0}" y1="{x_axis_y}" x2="{x1}" y2="{x_axis_y}" stroke="#000" stroke-width="5"/>')
        for tick in [0, 25, 50, 75, 100]:
            x = x0 + (x1 - x0) * tick / 100
            parts.append(f'<line x1="{x:.2f}" y1="{x_axis_y}" x2="{x:.2f}" y2="{x_axis_y + 22}" stroke="#000" stroke-width="4"/>')
            if tick:
                parts.append(f'<line x1="{x:.2f}" y1="{plot_top}" x2="{x:.2f}" y2="{x_axis_y}" stroke="#e6e6e6" stroke-width="2"/>')
            parts.append(f'<text class="bold" x="{x:.2f}" y="{x_axis_y + 72}" font-size="32" text-anchor="middle">{tick}</text>')
        parts.append(f'<text class="bold" x="{(x0 + x1) / 2:.2f}" y="1288" font-size="34" text-anchor="middle">Formation Percentage (%)</text>')
        base = stats[stats["stage"] == base_stage].set_index("product")
        new = stats[stats["stage"] == new_stage].set_index("product")
        for product in PRODUCTS:
            y = y_positions[product]
            base_percent = float(base.loc[product, "legacy_non_empty_percent"])
            new_percent = float(new.loc[product, "legacy_non_empty_percent"])
            base_count = int(base.loc[product, "legacy_non_empty_count"])
            new_count = int(new.loc[product, "legacy_non_empty_count"])
            base_rows = int(base.loc[product, "rows"])
            new_rows = int(new.loc[product, "rows"])
            if x0 == panels[0][3]:
                parts.append(f'<text class="bold" x="{x0 - 84}" y="{y + 58}" font-size="34">{product}</text>')
            base_w = (x1 - x0) * base_percent / 100
            new_w = (x1 - x0) * new_percent / 100
            parts.append(f'<rect x="{x0}" y="{y}" width="{base_w:.2f}" height="86" fill="{gray}" stroke="#000" stroke-width="3"/>')
            parts.append(f'<rect x="{x0}" y="{y + 26}" width="{new_w:.2f}" height="52" fill="{blue}" stroke="#000" stroke-width="3"/>')
            parts.append(f'<text class="bold" x="{min(x0 + base_w + 18, x1 - 290):.2f}" y="{y - 8}" font-size="30" fill="#4e4e4e">{base_percent:.1f}% ({base_count}/{base_rows})</text>')
            parts.append(f'<text class="bold" x="{min(x0 + new_w + 18, x1 - 300):.2f}" y="{y + 75}" font-size="30">{new_percent:.1f}% ({new_count}/{new_rows})</text>')
    legend_y = 1234
    legend_x = 1100
    parts.append(f'<rect x="{legend_x}" y="{legend_y}" width="64" height="36" fill="{gray}" stroke="#000" stroke-width="3"/>')
    parts.append(f'<text class="bold" x="{legend_x + 82}" y="{legend_y + 29}" font-size="26">Earlier stage</text>')
    parts.append(f'<rect x="{legend_x + 430}" y="{legend_y}" width="64" height="36" fill="{blue}" stroke="#000" stroke-width="3"/>')
    parts.append(f'<text class="bold" x="{legend_x + 512}" y="{legend_y + 29}" font-size="26">Later stage</text>')
    parts.append("</svg>")
    OUT_SVG.write_text("\n".join(parts), encoding="utf-8")


def main() -> None:
    tables = load_tables()
    stats = build_stats(tables)
    stats.to_csv(OUT_CSV, index=False)
    draw_png(stats)
    draw_svg(stats)
    print(OUT_CSV)
    print(OUT_PNG)
    print(OUT_SVG)
    print(OUT_PDF)


if __name__ == "__main__":
    main()
