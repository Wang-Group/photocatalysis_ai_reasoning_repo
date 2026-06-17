from __future__ import annotations

import argparse
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib

matplotlib.use("Agg")

import numpy as np
import pandas as pd

import NMR_process


REFERENCE_RANGE = np.linspace(-170, -150, 2001)
PRODUCT_RANGE = np.linspace(-70, -50, 2001)


@dataclass(frozen=True)
class SpectrumPair:
    sample_id: str
    before_dir: Path
    after_dir: Path

    @property
    def before_csv(self) -> Path:
        return self.before_dir / "spectrum_processed.csv"

    @property
    def after_csv(self) -> Path:
        return self.after_dir / "spectrum_processed.csv"


def natural_key(value: str | Path) -> list[Any]:
    text = Path(value).name if isinstance(value, Path) else value
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", text)]


def sample_id_from_name(name: str) -> str:
    match = re.match(r"^(\d+)", name)
    if not match:
        raise ValueError(f"Cannot infer numeric sample id from directory name: {name}")
    return match.group(1)


def find_spectrum_pairs(root: Path) -> list[SpectrumPair]:
    before_root = root / "dataset" / "before"
    after_root = root / "dataset" / "after"
    if not before_root.exists() or not after_root.exists():
        raise FileNotFoundError("Expected dataset/before and dataset/after below the analysis folder.")

    before_by_sample: dict[str, Path] = {}
    for before_dir in before_root.iterdir():
        if before_dir.is_dir() and before_dir.name.endswith("-F"):
            before_by_sample[sample_id_from_name(before_dir.name)] = before_dir

    pairs: list[SpectrumPair] = []
    for after_dir in sorted(after_root.iterdir(), key=natural_key):
        if not after_dir.is_dir() or not after_dir.name.endswith("-F"):
            continue
        sample_id = sample_id_from_name(after_dir.name)
        before_dir = before_by_sample.get(sample_id)
        if before_dir is None:
            raise FileNotFoundError(f"No matching before '-F' spectrum found for sample {sample_id}.")
        pair = SpectrumPair(sample_id=sample_id, before_dir=before_dir, after_dir=after_dir)
        if not pair.before_csv.exists():
            raise FileNotFoundError(pair.before_csv)
        if not pair.after_csv.exists():
            raise FileNotFoundError(pair.after_csv)
        pairs.append(pair)

    if not pairs:
        raise FileNotFoundError("No '-F' spectra were found in dataset/after.")
    return pairs


def process_pair(
    pair: SpectrumPair,
    *,
    peak_prominence: float = 0.3,
    plot: bool = False,
    verbose: bool = False,
) -> dict[str, Any]:
    data_before = pd.read_csv(pair.before_csv).values
    data_after = pd.read_csv(pair.after_csv).values

    shift = NMR_process.tool.calculate_shift(
        data_before,
        data_after,
        x_range=REFERENCE_RANGE,
        cross_correlate_flag=True,
        plot=False,
    )
    data_before[:, 0] = data_before[:, 0] + shift

    func_before = NMR_process.tool.interpolate_data(data=data_before)
    func_after = NMR_process.tool.interpolate_data(data=data_after)

    ref_peak_after = NMR_process.tool.plot_comparison_F(
        func_before,
        func_after,
        peak_prominence=peak_prominence,
        x_range=REFERENCE_RANGE,
        filter=500,
        plot=plot,
        verbose=verbose,
    )
    ref_integral_after = NMR_process.tool.integrate_ref(ref_peak_after, REFERENCE_RANGE, func_after)
    ref_peak_position = REFERENCE_RANGE[ref_peak_after[0][0]]

    ref_peak_before = NMR_process.tool.plot_comparison_F(
        func_after,
        func_before,
        peak_prominence=peak_prominence,
        x_range=REFERENCE_RANGE,
        filter=500,
        plot=False,
        verbose=verbose,
    )
    ref_integral_before = NMR_process.tool.integrate_ref(ref_peak_before, REFERENCE_RANGE, func_before)

    data_before[:, 1] = data_before[:, 1] / ref_integral_before
    data_after[:, 1] = data_after[:, 1] / ref_integral_after
    data_before[:, 1][data_before[:, 1] < 0] = 0
    data_after[:, 1][data_after[:, 1] < 0] = 0
    func_before = NMR_process.tool.interpolate_data(data=data_before)
    func_after = NMR_process.tool.interpolate_data(data=data_after)

    reactant_peak_set = NMR_process.tool.plot_comparison_F(
        func_before,
        func_after,
        peak_prominence=peak_prominence,
        x_range=PRODUCT_RANGE,
        filter=500,
        plot=False,
        verbose=verbose,
    )
    react_peak = func_before(PRODUCT_RANGE).argmax()

    substrate_peak_set = NMR_process.tool.plot_comparison_F(
        func_before,
        func_after,
        peak_prominence=peak_prominence,
        x_range=PRODUCT_RANGE,
        filter=500,
        plot=plot,
        verbose=verbose,
    )
    peaks, _, valid_peak, _, _, valid_left_lines, valid_right_lines = substrate_peak_set
    if False not in valid_peak:
        substrate_peak_position = None
        substrate_integral = None
    else:
        peak_idx = abs(peaks - react_peak).argmin()
        peak_x_max = valid_right_lines[peak_idx]
        peak_x_min = valid_left_lines[peak_idx]
        intensity = func_after(PRODUCT_RANGE)
        substrate_integral = intensity[(PRODUCT_RANGE > peak_x_min) * (PRODUCT_RANGE < peak_x_max)].mean() * (
            peak_x_max - peak_x_min
        )
        substrate_peak_position = PRODUCT_RANGE[peaks[peak_idx]]

    product_peak_set = NMR_process.tool.plot_comparison_F(
        func_before,
        func_after,
        peak_prominence=peak_prominence,
        x_range=PRODUCT_RANGE,
        filter=500,
        plot=False,
        verbose=verbose,
    )
    peaks, _, valid_peak, _, _, valid_left_lines, valid_right_lines = product_peak_set

    product_peak_positions: list[float] = []
    product_peak_integrals: list[float] = []
    for peak_index, is_valid in enumerate(valid_peak):
        if not is_valid:
            continue
        peak_position = PRODUCT_RANGE[peaks[peak_index]]
        lower = valid_left_lines[peak_index]
        upper = valid_right_lines[peak_index]
        integral = NMR_process.tool.integrate_peak(
            func=func_after,
            x_consider_range=PRODUCT_RANGE,
            lower=lower,
            upper=upper,
        )
        product_peak_positions.append(float(peak_position))
        product_peak_integrals.append(float(integral))

    relative_positions = [pos - ref_peak_position for pos in product_peak_positions]

    return {
        "sample_id": pair.sample_id,
        "before_dir": pair.before_dir.name,
        "after_dir": pair.after_dir.name,
        "ref_peak_position": float(ref_peak_position),
        "product_peak_positions": product_peak_positions,
        "product_peak_integrals": product_peak_integrals,
        "substrate_peak_position": None if substrate_peak_position is None else float(substrate_peak_position),
        "substrate_integral": None if substrate_integral is None else float(substrate_integral),
        "overall_yield": float(sum(product_peak_integrals)),
        "relative_positions": relative_positions,
    }


def group_product_positions(results: list[dict[str, Any]]) -> list[float]:
    relative_positions_all: list[float] = []
    for result in results:
        relative_positions_all.extend(result["relative_positions"])

    unique_relative_positions: list[float] = []
    for pos in sorted(set(relative_positions_all), reverse=True):
        if not unique_relative_positions or abs(unique_relative_positions[-1] - pos) > 0.07:
            unique_relative_positions.append(pos)
    return unique_relative_positions


def product_column_index(relative_position: float, unique_relative_positions: list[float]) -> int:
    closest_peak = min(unique_relative_positions, key=lambda x: abs(x - relative_position))
    return unique_relative_positions.index(closest_peak)


def build_summary_dataframe(results: list[dict[str, Any]], unique_relative_positions: list[float]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for result in results:
        row: dict[str, Any] = {
            "Sample_ID": result["sample_id"],
            "Before_Dir": result["before_dir"],
            "After_Dir": result["after_dir"],
            "Ref_after_peak_ppm": result["ref_peak_position"],
            "Ref_after_peak_integral": 1,
            "Substrate_peak_ppm": result["substrate_peak_position"],
            "Substrate_peak_integral": result["substrate_integral"],
            "Overall_Yield": result["overall_yield"],
        }
        for i in range(len(unique_relative_positions)):
            row[f"Product_peak_{i}_ppm"] = ""
            row[f"Product_peak_{i}_integral"] = ""
            row[f"Product_peak_{i}_relative_to_ref_ppm"] = ""

        for position, integral, relative_position in zip(
            result["product_peak_positions"],
            result["product_peak_integrals"],
            result["relative_positions"],
        ):
            idx = product_column_index(relative_position, unique_relative_positions)
            row[f"Product_peak_{idx}_ppm"] = position
            row[f"Product_peak_{idx}_integral"] = integral
            row[f"Product_peak_{idx}_relative_to_ref_ppm"] = relative_position

        rows.append(row)
    return pd.DataFrame(rows)


def build_legacy_dataframe(results: list[dict[str, Any]], unique_relative_positions: list[float]) -> pd.DataFrame:
    product_columns = [f"Product_peak_{i}" for i in range(len(unique_relative_positions))]
    value_columns = product_columns + ["Substrate_peak", "Ref_after_peak", "Overall Yield"]
    rows: list[dict[str, Any]] = []

    for result in results:
        row_peak_data = {col: "" for col in value_columns}
        row_integral_data = {col: "" for col in value_columns}

        row_peak_data["Ref_after_peak"] = result["ref_peak_position"]
        row_integral_data["Ref_after_peak"] = 1
        row_peak_data["Substrate_peak"] = result["substrate_peak_position"]
        row_integral_data["Substrate_peak"] = result["substrate_integral"]
        row_integral_data["Overall Yield"] = result["overall_yield"]

        for position, integral, relative_position in zip(
            result["product_peak_positions"],
            result["product_peak_integrals"],
            result["relative_positions"],
        ):
            peak_col = f"Product_peak_{product_column_index(relative_position, unique_relative_positions)}"
            row_peak_data[peak_col] = position
            row_integral_data[peak_col] = integral

        metadata = {
            "Sample_ID": result["sample_id"],
            "Before_Dir": result["before_dir"],
            "After_Dir": result["after_dir"],
        }
        rows.append({**metadata, "Row_Type": "peak_ppm", **row_peak_data})
        rows.append({**metadata, "Row_Type": "integral_or_yield", **row_integral_data})

    return pd.DataFrame(rows, columns=["Sample_ID", "Before_Dir", "After_Dir", "Row_Type", *value_columns]).fillna("")


def build_product_peak_dataframe(results: list[dict[str, Any]], unique_relative_positions: list[float]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for result in results:
        for position, integral, relative_position in zip(
            result["product_peak_positions"],
            result["product_peak_integrals"],
            result["relative_positions"],
        ):
            rows.append(
                {
                    "Sample_ID": result["sample_id"],
                    "After_Dir": result["after_dir"],
                    "Product_Group": f"Product_peak_{product_column_index(relative_position, unique_relative_positions)}",
                    "Peak_ppm": position,
                    "Integral": integral,
                    "Relative_to_ref_ppm": relative_position,
                }
            )
    return pd.DataFrame(rows)


def run_analysis(
    root: Path,
    *,
    peak_prominence: float = 0.3,
    plot: bool = False,
    verbose: bool = False,
) -> dict[str, pd.DataFrame]:
    pairs = find_spectrum_pairs(root)
    results = [
        process_pair(pair, peak_prominence=peak_prominence, plot=plot, verbose=verbose)
        for pair in pairs
    ]
    unique_relative_positions = group_product_positions(results)
    return {
        "summary": build_summary_dataframe(results, unique_relative_positions),
        "legacy_pairs": build_legacy_dataframe(results, unique_relative_positions),
        "product_peaks": build_product_peak_dataframe(results, unique_relative_positions),
    }


def write_results(tables: dict[str, pd.DataFrame], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for sheet_name, dataframe in tables.items():
            dataframe.to_excel(writer, sheet_name=sheet_name, index=False)
            worksheet = writer.sheets[sheet_name]
            worksheet.freeze_panes = "A2"
            for column_cells in worksheet.columns:
                values = [str(cell.value) if cell.value is not None else "" for cell in column_cells]
                width = min(max(max(len(value) for value in values) + 2, 12), 36)
                worksheet.column_dimensions[column_cells[0].column_letter].width = width
    return output_path


def main() -> None:
    default_root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Reprocess the F-NMR spectra and write result.xlsx.")
    parser.add_argument("--root", type=Path, default=default_root, help="Analysis folder containing dataset/.")
    parser.add_argument("--output", type=Path, default=None, help="Output workbook path.")
    parser.add_argument("--peak-prominence", type=float, default=0.3)
    parser.add_argument("--plot", action="store_true", help="Show diagnostic plots while processing.")
    parser.add_argument("--verbose", action="store_true", help="Print peak-matching diagnostics.")
    args = parser.parse_args()

    root = args.root.resolve()
    output = args.output.resolve() if args.output else root / "result.xlsx"
    tables = run_analysis(root, peak_prominence=args.peak_prominence, plot=args.plot, verbose=args.verbose)
    write_results(tables, output)
    print(f"Wrote {output}")
    print(f"Processed {len(tables['summary'])} samples.")


if __name__ == "__main__":
    main()
