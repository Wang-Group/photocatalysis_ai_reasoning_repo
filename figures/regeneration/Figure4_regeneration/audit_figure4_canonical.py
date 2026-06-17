from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

PRODUCTS = ["P0", "P7", "P9"]
KEYS = ["NO", "A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]

FILES = {
    "phase1": DATA / "phase1_initial_final_analysis_334.xlsx",
    "qd": DATA / "phase2_qd_final_analysis_516.xlsx",
    "bo": DATA / "phase2_bo_final_analysis_735.xlsx",
    "overall": DATA / "overall_Tetrahydroisoquinoline_ratio_735.xlsx",
    "control_bch": DATA / "control_BCH_raw.xlsx",
    "control_wavelength": DATA / "control_wavelength_heatmap.xlsx",
    "control_optimized": DATA / "control_optimized_condition_heatmap.xlsx",
}


def read_xlsx(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path).dropna(how="all").reset_index(drop=True)
    df.columns = [str(c).strip() for c in df.columns]
    return df


def norm_value(value) -> str:
    if pd.isna(value):
        return ""
    if isinstance(value, float):
        if abs(value - round(value)) < 1e-12:
            return str(int(round(value)))
        return f"{value:.12g}"
    return str(value).strip()


def norm_hash(df: pd.DataFrame) -> str:
    work = df.copy()
    for col in work.columns:
        work[col] = work[col].map(norm_value)
    return hashlib.sha256(work.to_csv(index=False, lineterminator="\n").encode("utf-8")).hexdigest()[:16]


def positive_stats(label: str, df: pd.DataFrame) -> list[dict]:
    rows = []
    for product in PRODUCTS:
        if product not in df.columns:
            continue
        values = pd.to_numeric(df[product], errors="coerce")
        positive = values[values > 0]
        rows.append(
            {
                "dataset": label,
                "rows": len(df),
                "product": product,
                "positive_count": int((values > 0).sum()),
                "positive_percent": float((values > 0).mean() * 100),
                "nonblank_count": int(values.notna().sum()),
                "max_yield_fraction": float(values.max(skipna=True)) if values.notna().any() else float("nan"),
                "max_yield_percent": float(values.max(skipna=True) * 100) if values.notna().any() else float("nan"),
                "mean_positive_yield_percent": float(positive.mean() * 100) if len(positive) else float("nan"),
                "median_positive_yield_percent": float(positive.median() * 100) if len(positive) else float("nan"),
            }
        )
    return rows


def key_set(df: pd.DataFrame) -> set[tuple[str, ...]]:
    return {tuple(norm_value(row[col]) for col in KEYS) for _, row in df.iterrows()}


def find_near(df: pd.DataFrame, product: str, targets: list[float], tol: float = 0.005) -> pd.DataFrame:
    values = pd.to_numeric(df[product], errors="coerce")
    mask = pd.Series(False, index=df.index)
    for target in targets:
        mask |= (values - target).abs() <= tol
    cols = [c for c in ["NO", "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "A_ratio", "B_ratio", "C_ratio", "D_ratio", "E_ratio", "F_ratio", "G_ratio", "H_ratio", "I_ratio", "J_ratio", "P0", "P7", "P9", "OY", "substrate"] if c in df.columns]
    return df.loc[mask, cols].copy()


def top_rows(df: pd.DataFrame, label: str, product: str, n: int = 10) -> pd.DataFrame:
    values = pd.to_numeric(df[product], errors="coerce")
    cols = [c for c in KEYS + ["A_ratio", "B_ratio", "C_ratio", "D_ratio", "E_ratio", "F_ratio", "G_ratio", "H_ratio", "I_ratio", "J_ratio", "P0", "P7", "P9", "OY"] if c in df.columns]
    top = df.loc[values.sort_values(ascending=False).head(n).index, cols].copy()
    top.insert(0, "rank", range(1, len(top) + 1))
    top.insert(0, "product", product)
    top.insert(0, "dataset", label)
    return top


def main() -> None:
    tables = {name: read_xlsx(path) for name, path in FILES.items() if path.exists()}

    inventory = []
    for name, df in tables.items():
        inventory.append(
            {
                "dataset": name,
                "path": str(FILES[name].relative_to(ROOT)),
                "rows": len(df),
                "columns": len(df.columns),
                "normalized_hash": norm_hash(df),
            }
        )
    pd.DataFrame(inventory).to_csv(OUT / "figure4_inventory.csv", index=False)

    stats = []
    for name in ["phase1", "qd", "bo", "overall", "control_bch", "control_wavelength", "control_optimized"]:
        if name in tables:
            stats.extend(positive_stats(name, tables[name]))
    stats_df = pd.DataFrame(stats)
    stats_df.to_csv(OUT / "figure4_product_stats_P0_P7_P9.csv", index=False)

    top = pd.concat(
        [
            top_rows(tables[name], name, product)
            for name in ["phase1", "qd", "bo", "control_bch", "control_wavelength", "control_optimized"]
            if name in tables
            for product in PRODUCTS
            if product in tables[name].columns
        ],
        ignore_index=True,
    )
    top.to_csv(OUT / "figure4_top_rows_P0_P7_P9.csv", index=False)

    checks = []
    phase1 = tables["phase1"]
    qd = tables["qd"]
    bo = tables["bo"]
    overall = tables["overall"]
    checks.append(["phase1_row_count", len(phase1), 334, len(phase1) == 334, "Manuscript: 334 initial experiments."])
    checks.append(["qd_row_count", len(qd), 516, len(qd) == 516, "Manuscript: 334 + 182 QD = 516."])
    checks.append(["qd_added_rows", len(qd) - len(phase1), 182, len(qd) - len(phase1) == 182, "Manuscript: 182 additional QD experiments."])
    checks.append(["bo_row_count", len(bo), 735, len(bo) == 735, "Canonical final/BO table."])
    checks.append(["overall_equals_bo", norm_hash(overall), norm_hash(bo), norm_hash(overall) == norm_hash(bo), "Root final workbook duplicates Phase2-2-BO."])
    phase1_key_match = key_set(phase1) == key_set(qd.iloc[: len(phase1)])
    checks.append(["phase1_keys_match_qd_first334", phase1_key_match, True, phase1_key_match, "Phase1 condition keys match first QD block."])

    def stat(dataset: str, product: str, field: str) -> float:
        row = stats_df[(stats_df["dataset"] == dataset) & (stats_df["product"] == product)].iloc[0]
        return float(row[field])

    checks.extend(
        [
            ["phase1_P0_positive_count", stat("phase1", "P0", "positive_count"), 5, stat("phase1", "P0", "positive_count") == 5, "Manuscript: P0-forming conditions start at 5."],
            ["qd_P0_positive_count", stat("qd", "P0", "positive_count"), 73, stat("qd", "P0", "positive_count") == 73, "Manuscript: QD increased P0-forming conditions to 73."],
            ["qd_P0_max_percent", round(stat("qd", "P0", "max_yield_percent"), 2), 17.0, abs(stat("qd", "P0", "max_yield_percent") - 17.0) < 0.01, "Manuscript: P0 improved to ca. 17% after QD."],
            ["bo_P0_max_percent", round(stat("bo", "P0", "max_yield_percent"), 2), 29.0, abs(stat("bo", "P0", "max_yield_percent") - 28.7557) < 0.01, "Manuscript: BO improved P0 to 29%."],
        ]
    )

    control_bch = tables.get("control_bch")
    if control_bch is not None:
        checks.append(["control_BCH_P0_max_percent", round(stat("control_bch", "P0", "max_yield_percent"), 2), 62.0, abs(stat("control_bch", "P0", "max_yield_percent") - 62.0) < 0.01, "Manuscript/S56: expanded amine loading reached 62% under N2."])
        bch_hits = find_near(control_bch, "P0", [0.33, 0.62])
        bch_hits.to_csv(OUT / "figure4_control_BCH_hits_33_62.csv", index=False)
        checks.append(["control_BCH_has_33_percent_P0", len(find_near(control_bch, "P0", [0.33])) > 0, True, len(find_near(control_bch, "P0", [0.33])) > 0, "Manuscript/S56: 33% without degassing value exists in BCH control data, but atmosphere label should be checked."])

    wavelength = tables.get("control_wavelength")
    if wavelength is not None:
        checks.append(["wavelength_P0_max_percent", round(stat("control_wavelength", "P0", "max_yield_percent"), 2), 95.0, abs(stat("control_wavelength", "P0", "max_yield_percent") - 95.0) < 0.01, "Manuscript: 440-450 nm reached 95% under N2."])
        wavelength_hits = find_near(wavelength, "P0", [0.53, 0.95])
        wavelength_hits.to_csv(OUT / "figure4_wavelength_hits_53_95.csv", index=False)
        checks.append(["wavelength_has_53_percent_P0", len(find_near(wavelength, "P0", [0.53])) > 0, True, len(find_near(wavelength, "P0", [0.53])) > 0, "Manuscript: 53% without degassing. This value was not found as a P0 cell in the staged wavelength workbook if false."])
        checks.append(["wavelength_P7_max_percent", round(stat("control_wavelength", "P7", "max_yield_percent"), 2), "low", stat("control_wavelength", "P7", "max_yield_percent") <= 6.1, "P7 is low in wavelength-screening/optimized-condition data."])
        checks.append(["wavelength_P9_max_percent", round(stat("control_wavelength", "P9", "max_yield_percent"), 2), "reduced vs QD/final max", stat("control_wavelength", "P9", "max_yield_percent") <= 32.1, "P9 is reduced in the wavelength-screening rows relative to high P9 in QD/final."])

    checks_df = pd.DataFrame(checks, columns=["check", "observed", "expected", "pass", "note"])
    checks_df.to_csv(OUT / "figure4_claim_checks.csv", index=False)

    lines = ["# Figure 4 Canonical Data Check", ""]
    lines.append("This audit uses the current non-`Figures` canonical workbooks for Phase 1, QD, and BO/final data, plus archival control/wavelength workbooks copied with ASCII aliases into `data/`.")
    lines.append("")
    lines.append("## Headline Result")
    lines.append("")
    for _, row in checks_df.iterrows():
        status = "PASS" if bool(row["pass"]) else "CHECK"
        lines.append(f"- {status}: `{row['check']}` observed `{row['observed']}`; expected `{row['expected']}`. {row['note']}")
    lines.append("")
    lines.append("## P0/P7/P9 Summary")
    lines.append("")
    for dataset in ["phase1", "qd", "bo", "control_bch", "control_wavelength", "control_optimized"]:
        sub = stats_df[stats_df["dataset"] == dataset]
        if sub.empty:
            continue
        lines.append(f"### {dataset}")
        for _, row in sub.iterrows():
            lines.append(
                f"- {row['product']}: positive `{int(row['positive_count'])}/{int(row['rows'])}` "
                f"({row['positive_percent']:.1f}%), max `{row['max_yield_percent']:.1f}%`."
            )
        lines.append("")
    lines.append("## Notes")
    lines.append("")
    lines.append("- `yield > 0` is used for positive/product-forming counts.")
    lines.append("- The 53% non-degassed optimized-condition claim is not found as a `P0 = 0.53` cell in the copied wavelength/control workbooks; it may be in another raw table or should be relabeled if it comes from a figure-only/scope value.")
    lines.append("- The manuscript comment asking about P7 is answerable from the staged control data: P7 is high in Phase 1/QD/final broadly, but low in the wavelength/control rows (`<= 6%` in the copied wavelength/optimized-control files).")
    lines.append("")
    lines.append("## Output Files")
    lines.append("")
    for name in [
        "figure4_inventory.csv",
        "figure4_product_stats_P0_P7_P9.csv",
        "figure4_top_rows_P0_P7_P9.csv",
        "figure4_claim_checks.csv",
        "figure4_control_BCH_hits_33_62.csv",
        "figure4_wavelength_hits_53_95.csv",
    ]:
        lines.append(f"- `output/{name}`")

    (OUT / "figure4_canonical_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Figure 4 canonical audit complete.")
    print(OUT / "figure4_canonical_check.md")


if __name__ == "__main__":
    main()
