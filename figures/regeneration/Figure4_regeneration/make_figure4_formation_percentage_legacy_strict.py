from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)

FILES = {
    "initial": DATA / "phase1_initial_final_analysis_334.xlsx",
    "after_ga": DATA / "phase2_ga_final_analysis_516.xlsx",
    "after_bo": DATA / "phase2_bo_final_analysis_735.xlsx",
}

PRODUCTS = ["P0", "P1", "P7", "P8", "P9", "P11"]
PRODUCT_STEM = "p0_p1_p7_p8_p9_p11"

CSV_OUT = OUT / "figure4_formation_percentage_legacy_strict_stats.csv"


def read_table(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name="Sheet1").dropna(how="all").reset_index(drop=True)
    df.columns = [str(col).strip() for col in df.columns]
    return df


def formation_percent(df: pd.DataFrame, p_cols: list[str]) -> pd.Series:
    # Strictly follows the old notebook: formed = non-empty product cell.
    return df[p_cols].notna().sum() / len(df) * 100


def sorted_p_cols(cols) -> list[str]:
    p_cols = [col for col in cols if str(col).startswith("P")]
    return sorted(p_cols, key=lambda x: int(str(x)[1:]) if str(x)[1:].isdigit() else str(x))


def build_stats(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for stage, df in tables.items():
        for product in PRODUCTS:
            values = pd.to_numeric(df[product], errors="coerce")
            rows.append(
                {
                    "stage": stage,
                    "rows": len(df),
                    "product": product,
                    "formation_count_notna": int(df[product].notna().sum()),
                    "formation_percent_notna": float(df[product].notna().mean() * 100),
                    "positive_count": int((values > 0).sum()),
                    "zero_count": int((values == 0).sum()),
                    "blank_count": int(values.isna().sum()),
                }
            )
    return pd.DataFrame(rows)


def save_current(stem: str) -> None:
    for suffix in ["png", "svg", "pdf"]:
        plt.savefig(OUT / f"{stem}.{suffix}", dpi=600, bbox_inches="tight")


def save_current_fixed(stem: str, fig) -> None:
    for suffix in ["png", "svg", "pdf"]:
        fig.savefig(OUT / f"{stem}.{suffix}", dpi=600)


def draw_overlay(
    comp: pd.DataFrame,
    base_col: str,
    new_col: str,
    base_label: str,
    new_label: str,
    stem: str,
) -> None:
    n = len(comp)
    y = np.arange(n)

    plt.figure(figsize=(14, max(10, 0.45 * n)))

    plt.barh(
        y,
        comp[base_col],
        height=0.6,
        color="lightgray",
        edgecolor="black",
        label=base_label,
        zorder=1,
    )

    bars_fg = plt.barh(
        y,
        comp[new_col],
        height=0.32,
        color="skyblue",
        edgecolor="black",
        label=new_label,
        zorder=2,
    )

    plt.axvline(x=100, color="red", linestyle="--", linewidth=2, zorder=0)

    for bar in bars_fg:
        val = bar.get_width()
        plt.text(
            val + 1,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}%",
            va="center",
            ha="left",
            fontname="Arial",
            fontweight="bold",
            fontsize=28,
            color="black",
        )

    plt.yticks(y, comp.index, fontname="Arial", fontweight="bold", fontsize=36)
    plt.xticks(fontname="Arial", fontweight="bold", fontsize=36)
    plt.xlabel("Formation Percentage (%)", fontname="Arial", fontweight="bold", fontsize=36)
    plt.xlim(0, 100)
    plt.gca().invert_yaxis()
    plt.legend(
        prop={"family": "Arial", "size": 24, "weight": "bold"},
        frameon=False,
        loc="lower right",
    )
    plt.tight_layout()

    save_current(stem)
    plt.close()


def draw_single_stage(comp: pd.DataFrame, value_col: str, stage_label: str, stem: str) -> None:
    y = np.arange(len(comp))

    plt.figure(figsize=(12, 12))

    bars_fg = plt.barh(
        y,
        comp[value_col],
        height=0.6,
        color="skyblue",
        edgecolor="black",
        zorder=1,
    )

    plt.axvline(x=100, color="red", linestyle="--", linewidth=2, zorder=0)

    for bar in bars_fg:
        val = bar.get_width()
        plt.text(
            val + 1,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}%",
            va="center",
            ha="left",
            fontname="Arial",
            fontweight="bold",
            fontsize=42,
            color="black",
        )

    plt.yticks(y, comp.index, fontname="Arial", fontweight="bold", fontsize=36)
    plt.xticks(fontname="Arial", fontweight="bold", fontsize=36)
    plt.xlabel("Formation Percentage (%)", fontname="Arial", fontweight="bold", fontsize=36)
    plt.xlim(0, 100)
    plt.gca().invert_yaxis()
    plt.tight_layout()

    save_current_fixed(stem, plt.gcf())
    plt.close()


def main() -> None:
    tables = {name: read_table(path) for name, path in FILES.items()}
    expected = {"initial": 334, "after_ga": 516, "after_bo": 735}
    for name, rows in expected.items():
        if len(tables[name]) != rows:
            raise ValueError(f"{name} should have {rows} rows, found {len(tables[name])}")

    missing = {name: [p for p in PRODUCTS if p not in df.columns] for name, df in tables.items()}
    missing = {name: cols for name, cols in missing.items() if cols}
    if missing:
        raise ValueError(f"Missing product columns: {missing}")

    stats = build_stats(tables)
    stats.to_csv(CSV_OUT, index=False)

    initial_only = pd.DataFrame(
        {
            "Formation": PRODUCTS,
            "Initial_334": formation_percent(tables["initial"], PRODUCTS).reindex(PRODUCTS).values,
        }
    ).set_index("Formation")
    draw_single_stage(
        initial_only,
        "Initial_334",
        "Initial 334",
        f"figure4_formation_percentage_initial_sampling_{PRODUCT_STEM}_legacy_style",
    )

    all_ga_cols = sorted_p_cols(tables["after_ga"].columns)
    common_bo_cols = sorted_p_cols(set(tables["after_ga"].columns) & set(tables["after_bo"].columns))

    all_initial_vs_ga = pd.DataFrame(
        {
            "Formation": all_ga_cols,
            "Initial_334": formation_percent(tables["initial"], all_ga_cols).reindex(all_ga_cols).values,
            "GA_All": formation_percent(tables["after_ga"], all_ga_cols).reindex(all_ga_cols).values,
        }
    ).set_index("Formation")
    draw_overlay(
        all_initial_vs_ga,
        "Initial_334",
        "GA_All",
        "Initial 334",
        "GA (All Data)",
        "figure4_formation_percentage_initial_to_ga_all_products_legacy_strict",
    )

    all_ga_vs_bo = pd.DataFrame(
        {
            "Formation": common_bo_cols,
            "GA": formation_percent(tables["after_ga"], common_bo_cols).reindex(common_bo_cols).values,
            "BO": formation_percent(tables["after_bo"], common_bo_cols).reindex(common_bo_cols).values,
        }
    ).set_index("Formation")
    draw_overlay(
        all_ga_vs_bo,
        "GA",
        "BO",
        "GA",
        "BO",
        "figure4_formation_percentage_ga_to_bo_all_products_legacy_strict",
    )

    initial_vs_ga = pd.DataFrame(
        {
            "Formation": PRODUCTS,
            "Initial_334": formation_percent(tables["initial"], PRODUCTS).reindex(PRODUCTS).values,
            "GA_All": formation_percent(tables["after_ga"], PRODUCTS).reindex(PRODUCTS).values,
        }
    ).set_index("Formation")
    draw_overlay(
        initial_vs_ga,
        "Initial_334",
        "GA_All",
        "Initial 334",
        "GA (All Data)",
        "figure4_formation_percentage_initial_to_ga_legacy_strict",
    )

    ga_vs_bo = pd.DataFrame(
        {
            "Formation": PRODUCTS,
            "GA": formation_percent(tables["after_ga"], PRODUCTS).reindex(PRODUCTS).values,
            "BO": formation_percent(tables["after_bo"], PRODUCTS).reindex(PRODUCTS).values,
        }
    ).set_index("Formation")
    draw_overlay(
        ga_vs_bo,
        "GA",
        "BO",
        "GA",
        "BO",
        "figure4_formation_percentage_ga_to_bo_legacy_strict",
    )

    print(CSV_OUT)
    print(OUT / f"figure4_formation_percentage_initial_sampling_{PRODUCT_STEM}_legacy_style.png")
    print(OUT / "figure4_formation_percentage_initial_to_ga_all_products_legacy_strict.png")
    print(OUT / "figure4_formation_percentage_ga_to_bo_all_products_legacy_strict.png")
    print(OUT / "figure4_formation_percentage_initial_to_ga_legacy_strict.png")
    print(OUT / "figure4_formation_percentage_ga_to_bo_legacy_strict.png")


if __name__ == "__main__":
    main()
