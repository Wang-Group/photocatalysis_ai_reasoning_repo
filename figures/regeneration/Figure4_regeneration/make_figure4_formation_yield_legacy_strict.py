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

FOCUSED_PRODUCTS = ["P0", "P1", "P7", "P8", "P9", "P11"]
FOCUSED_STEM = "p0_p1_p7_p8_p9_p11"
CSV_OUT = OUT / "figure4_formation_yield_legacy_strict_stats.csv"


def read_table(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name="Sheet1").dropna(how="all").reset_index(drop=True)
    df.columns = [str(col).strip() for col in df.columns]
    return df


def sorted_p_cols(cols) -> list[str]:
    p_cols = [col for col in cols if str(col).startswith("P")]
    return sorted(p_cols, key=lambda x: int(str(x)[1:]) if str(x)[1:].isdigit() else str(x))


def formation_percent(df: pd.DataFrame, p_cols: list[str]) -> pd.Series:
    # Strictly follows the old notebook: formed = non-empty product cell.
    return df[p_cols].notna().sum() / len(df) * 100


def max_yield_percent(df: pd.DataFrame, p_cols: list[str]) -> pd.Series:
    numeric = df[p_cols].apply(pd.to_numeric, errors="coerce")
    max_yield = numeric.max(axis=0, skipna=True)
    if max_yield.notna().any() and float(max_yield.max(skipna=True)) <= 1.0:
        max_yield = max_yield * 100
    return max_yield


def build_stats(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    all_products = sorted_p_cols(set().union(*(df.columns for df in tables.values())))
    rows = []
    for stage, df in tables.items():
        present_products = [product for product in all_products if product in df.columns]
        formation = formation_percent(df, present_products)
        max_yield = max_yield_percent(df, present_products)
        for product in present_products:
            values = pd.to_numeric(df[product], errors="coerce")
            rows.append(
                {
                    "stage": stage,
                    "rows": len(df),
                    "product": product,
                    "formation_count_notna": int(df[product].notna().sum()),
                    "formation_percent_notna": float(formation.loc[product]),
                    "max_yield_percent": float(max_yield.loc[product]) if pd.notna(max_yield.loc[product]) else np.nan,
                    "positive_count": int((values > 0).sum()),
                    "zero_count": int((values == 0).sum()),
                    "blank_count": int(values.isna().sum()),
                }
            )
    return pd.DataFrame(rows)


def set_arial_xticks(ax, size: int) -> None:
    ax.tick_params(axis="x", labelsize=size)
    for lbl in ax.get_xticklabels():
        lbl.set_fontname("Arial")
        lbl.set_fontweight("bold")


def set_xlim_with_padding(ax, data, hard_max=None, pad_frac=0.03, min_pad=1.0) -> None:
    data = np.asarray(data, dtype=float)
    finite = data[np.isfinite(data)]
    xmax = np.nanmax(finite) if finite.size else 0.0
    use_max = hard_max if hard_max is not None else xmax
    pad_base = hard_max if hard_max is not None else max(100, xmax)
    pad = max(min_pad, pad_frac * pad_base)
    ax.set_xlim(0, use_max + pad)


def save_current(stem: str) -> None:
    for suffix in ["png", "svg", "pdf"]:
        plt.savefig(OUT / f"{stem}.{suffix}", dpi=600, bbox_inches="tight")


def save_current_fixed(stem: str, fig) -> None:
    for suffix in ["png", "svg", "pdf"]:
        fig.savefig(OUT / f"{stem}.{suffix}", dpi=600)


def draw_combined(
    formation_df: pd.DataFrame,
    yield_df: pd.DataFrame,
    base_col: str,
    new_col: str,
    base_label: str,
    new_label: str,
    stem: str,
    legend_below: bool = False,
    target_ratio: float | None = None,
    fixed_canvas: bool = False,
    extra_top_rows: float = 0.0,
    extra_bottom_rows: float = 0.0,
    legend_loc: str = "lower right",
) -> None:
    # Matches the old combined notebook cells: two panels, horizontal overlay bars,
    # gray background for earlier data and skyblue overlay for later data.
    if target_ratio is None:
        figsize = (10.2, 5.9)
    else:
        fixed_height = 5.8
        figsize = (target_ratio * fixed_height, fixed_height)
    fig, axes = plt.subplots(1, 2, figsize=figsize)
    plt.subplots_adjust(wspace=0.4)

    bar_height_bg = 0.6
    bar_height_fg = 0.32
    fontsize_labels = 24
    fontsize_ticks = 24

    ax = axes[0]
    y = np.arange(len(formation_df))
    ax.barh(
        y,
        formation_df[base_col],
        height=bar_height_bg,
        color="lightgray",
        edgecolor="black",
        zorder=1,
    )
    bars_fg = ax.barh(
        y,
        formation_df[new_col],
        height=bar_height_fg,
        color="skyblue",
        edgecolor="black",
        zorder=2,
    )
    for bar in bars_fg:
        val = bar.get_width()
        ax.text(
            val + 0.8,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}%",
            va="center",
            ha="left",
            fontname="Arial",
            fontweight="bold",
            fontsize=fontsize_labels,
            color="black",
        )
    ax.set_yticks(y)
    ax.set_yticklabels(formation_df.index, fontname="Arial", fontweight="bold", fontsize=fontsize_ticks)
    ax.set_xlabel("Formation Percentage (%)", fontname="Arial", fontweight="bold", fontsize=fontsize_labels)
    ax.invert_yaxis()
    if extra_top_rows or extra_bottom_rows:
        ax.set_ylim(len(y) - 0.5 + extra_bottom_rows, -0.5 - extra_top_rows)
    formation_xmax = 115 if legend_below else 100
    set_xlim_with_padding(ax, formation_df[new_col].values, hard_max=formation_xmax)
    set_arial_xticks(ax, fontsize_ticks)

    ax = axes[1]
    y = np.arange(len(yield_df))
    ax.barh(
        y,
        yield_df[base_col],
        height=bar_height_bg,
        color="lightgray",
        edgecolor="black",
        label=base_label,
        zorder=1,
    )
    bars_fg = ax.barh(
        y,
        yield_df[new_col],
        height=bar_height_fg,
        color="skyblue",
        edgecolor="black",
        label=new_label,
        zorder=2,
    )
    for bar in bars_fg:
        val = bar.get_width()
        ax.text(
            val + 0.8,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}%",
            va="center",
            ha="left",
            fontname="Arial",
            fontweight="bold",
            fontsize=fontsize_labels,
            color="black",
        )
    ax.set_yticks(y)
    ax.set_yticklabels([""] * len(yield_df))
    ax.set_xlabel("Highest Yield (%)", fontname="Arial", fontweight="bold", fontsize=fontsize_labels)
    ax.invert_yaxis()
    if extra_top_rows or extra_bottom_rows:
        ax.set_ylim(len(y) - 0.5 + extra_bottom_rows, -0.5 - extra_top_rows)
    if not legend_below:
        ax.legend(
            [base_label, new_label],
            prop={"family": "Arial", "size": fontsize_ticks, "weight": "bold"},
            frameon=False,
            loc=legend_loc,
        )
    set_xlim_with_padding(ax, yield_df[new_col].values, hard_max=115)
    set_arial_xticks(ax, fontsize_ticks)

    if legend_below:
        handles, labels = ax.get_legend_handles_labels()
        fig.legend(
            handles,
            labels,
            prop={"family": "Arial", "size": 18, "weight": "bold"},
            frameon=False,
            loc="lower center",
            bbox_to_anchor=(0.56, 0.01),
            ncol=2,
        )
        plt.tight_layout(rect=[0, 0.12, 1, 1])
    else:
        plt.tight_layout()
    if fixed_canvas:
        save_current_fixed(stem, fig)
    else:
        save_current(stem)
    plt.close(fig)


def build_pair(
    tables: dict[str, pd.DataFrame],
    base_stage: str,
    new_stage: str,
    p_cols: list[str],
    base_col: str,
    new_col: str,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    formation_df = pd.DataFrame(
        {
            "Formation": p_cols,
            base_col: formation_percent(tables[base_stage], p_cols).reindex(p_cols).values,
            new_col: formation_percent(tables[new_stage], p_cols).reindex(p_cols).values,
        }
    ).set_index("Formation")
    yield_df = pd.DataFrame(
        {
            "Formation": p_cols,
            base_col: max_yield_percent(tables[base_stage], p_cols).reindex(p_cols).values,
            new_col: max_yield_percent(tables[new_stage], p_cols).reindex(p_cols).values,
        }
    ).set_index("Formation")
    return formation_df, yield_df


def main() -> None:
    tables = {name: read_table(path) for name, path in FILES.items()}
    expected = {"initial": 334, "after_ga": 516, "after_bo": 735}
    for name, rows in expected.items():
        if len(tables[name]) != rows:
            raise ValueError(f"{name} should have {rows} rows, found {len(tables[name])}")

    stats = build_stats(tables)
    stats.to_csv(CSV_OUT, index=False)

    all_ga_cols = sorted_p_cols(tables["after_ga"].columns)
    common_bo_cols = sorted_p_cols(set(tables["after_ga"].columns) & set(tables["after_bo"].columns))

    jobs = [
        (
            "initial",
            "after_ga",
            all_ga_cols,
            "Initial_334",
            "After_GA",
            "Initial",
            "GA",
            "figure4_formation_yield_initial_to_ga_all_products_legacy_strict",
        ),
        (
            "initial",
            "after_ga",
            all_ga_cols,
            "Initial_334",
            "After_GA",
            "Initial",
            "GA",
            "figure4_formation_yield_initial_to_ga_all_products_previous_style",
        ),
        (
            "after_ga",
            "after_bo",
            common_bo_cols,
            "After_GA",
            "After_BO",
            "GA",
            "BO",
            "figure4_formation_yield_ga_to_bo_all_products_legacy_strict",
        ),
        (
            "initial",
            "after_ga",
            FOCUSED_PRODUCTS,
            "Initial_334",
            "After_GA",
            "Initial",
            "GA",
            f"figure4_formation_yield_initial_to_ga_{FOCUSED_STEM}_legacy_strict",
        ),
        (
            "initial",
            "after_ga",
            FOCUSED_PRODUCTS,
            "Initial_334",
            "After_GA",
            "Initial",
            "GA",
            f"figure4_formation_yield_initial_to_ga_{FOCUSED_STEM}_previous_style",
        ),
        (
            "after_ga",
            "after_bo",
            FOCUSED_PRODUCTS,
            "After_GA",
            "After_BO",
            "GA",
            "BO",
            f"figure4_formation_yield_ga_to_bo_{FOCUSED_STEM}_legacy_strict",
        ),
        (
            "after_ga",
            "after_bo",
            FOCUSED_PRODUCTS,
            "After_GA",
            "After_BO",
            "GA",
            "BO",
            f"figure4_formation_yield_ga_to_bo_{FOCUSED_STEM}_previous_style",
        ),
    ]

    for base_stage, new_stage, p_cols, base_col, new_col, base_label, new_label, stem in jobs:
        missing = {
            stage: [product for product in p_cols if product not in tables[stage].columns]
            for stage in [base_stage, new_stage]
        }
        missing = {stage: cols for stage, cols in missing.items() if cols}
        if missing:
            raise ValueError(f"Missing products for {stem}: {missing}")
        formation_df, yield_df = build_pair(tables, base_stage, new_stage, p_cols, base_col, new_col)
        fixed_previous_style = stem.endswith("_previous_style")
        focused_previous_style = fixed_previous_style and p_cols == FOCUSED_PRODUCTS
        previous_style_ratio = (1003 / 580) if base_stage == "initial" else (989 / 580)
        draw_combined(
            formation_df,
            yield_df,
            base_col,
            new_col,
            base_label,
            new_label,
            stem,
            target_ratio=previous_style_ratio if fixed_previous_style else None,
            fixed_canvas=fixed_previous_style,
            extra_top_rows=0.0,
            extra_bottom_rows=0.0,
            legend_loc="upper right" if focused_previous_style else "lower right",
        )
        print(OUT / f"{stem}.png")

        if p_cols == FOCUSED_PRODUCTS and stem.endswith("_legacy_strict"):
            clean_stem = stem.replace("_legacy_strict", "_legacy_style_clean")
            target_ratio = (1003 / 580) if base_stage == "initial" else (989 / 580)
            draw_combined(
                formation_df,
                yield_df,
                base_col,
                new_col,
                base_label,
                new_label,
                clean_stem,
                legend_below=True,
                target_ratio=target_ratio,
                fixed_canvas=True,
            )
            print(OUT / f"{clean_stem}.png")

    print(CSV_OUT)


if __name__ == "__main__":
    main()
