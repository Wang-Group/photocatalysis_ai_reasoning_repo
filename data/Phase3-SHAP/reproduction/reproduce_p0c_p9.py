from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import sys
from pathlib import Path

import joblib
import matplotlib
import numpy as np
import pandas as pd
import shap
import sklearn
from sklearn.metrics import accuracy_score, confusion_matrix, roc_auc_score
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.tree import DecisionTreeClassifier

matplotlib.use("Agg")
import matplotlib.pyplot as plt


TARGETS = ("P0C", "P9")
CATEGORICAL_COLUMNS = list("ABCDEFGHIJ")
CONDITION_COLUMNS = [
    "NO_cleaned",
    "A",
    "B",
    "C",
    "D",
    "E",
    "F",
    "G",
    "H",
    "I",
    "J",
    "A_ratio",
    "B_ratio",
    "C_ratio",
    "E_ratio",
    "F_ratio",
    "G_ratio",
    "H_ratio",
    "I_ratio",
    "J_ratio",
]
PARAM_GRID = {
    "max_depth": [10, 20, 30, 40, 50],
    "min_samples_split": [2, 5, 10],
    "min_samples_leaf": [1, 2, 5, 10],
}
EXPECTED_METRICS = {
    "P0C": {
        "train_accuracy": 0.9098039215686274,
        "test_accuracy": 0.9114583333333334,
        "roc_auc_hard_label": 0.90234375,
    },
    "P9": {
        "train_accuracy": 0.7947712418300653,
        "test_accuracy": 0.7864583333333334,
        "roc_auc_hard_label": 0.7853886235345202,
    },
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def dataframe_digest(frame: pd.DataFrame) -> str:
    digest = hashlib.sha256()
    digest.update("\x1f".join(map(str, frame.columns)).encode("utf-8"))
    digest.update(pd.util.hash_pandas_object(frame, index=True).values.tobytes())
    return digest.hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


def detect_sheets(workbook: Path) -> tuple[str, str]:
    sheet_names = pd.ExcelFile(workbook).sheet_names
    condition_sheet = "\u6761\u4ef6" if "\u6761\u4ef6" in sheet_names else "conditions"
    product_sheet = "\u4ea7\u7269" if "\u4ea7\u7269" in sheet_names else "products"
    if condition_sheet not in sheet_names or product_sheet not in sheet_names:
        raise ValueError(f"Cannot identify condition/product sheets: {sheet_names}")
    return condition_sheet, product_sheet


def clean_product_name(column: object) -> str:
    name = str(column)
    return name.split("DMA")[0].split("\u4e09")[0].split("(")[0].split("-")[0].strip()


def numeric_prefix(value: object) -> float:
    if pd.isna(value):
        return 0.0
    if isinstance(value, (bool, np.bool_)):
        return float(value)
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)
    match = re.match(r"^\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)", str(value))
    if not match:
        raise ValueError(f"No numeric prefix in value: {value!r}")
    return float(match.group(1))


def prepare_dataset(workbook: Path, output_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, dict]:
    condition_sheet, product_sheet = detect_sheets(workbook)
    conditions = pd.read_excel(workbook, sheet_name=condition_sheet)
    products = pd.read_excel(workbook, sheet_name=product_sheet)

    conditions["NO_cleaned"] = conditions["NO"].astype(str)
    encoded = pd.get_dummies(
        conditions[CONDITION_COLUMNS].copy(),
        columns=CATEGORICAL_COLUMNS,
        dtype=int,
    )
    encoded_shape = list(encoded.shape)
    pre_match_unique = encoded.apply(pd.Series.nunique)
    removed_pre_match_constants = pre_match_unique[pre_match_unique == 1].index.tolist()
    encoded = encoded.loc[:, pre_match_unique != 1]

    product_columns = [column for column in products.columns if str(column).startswith("P")]
    products = products.rename(columns={column: clean_product_name(column) for column in product_columns})
    missing_targets = sorted(set(TARGETS) - set(products.columns))
    if missing_targets:
        raise ValueError(f"Missing target columns after name cleaning: {missing_targets}")
    products["NO_cleaned"] = products["NO"].astype(str)

    chemical_shift_rows = products.iloc[::2].reset_index(drop=True)
    yield_rows = products.iloc[1::2].reset_index(drop=True)
    yield_rows["NO_cleaned"] = chemical_shift_rows["NO_cleaned"].values

    condition_ids = set(encoded["NO_cleaned"].dropna())
    product_ids = set(chemical_shift_rows["NO_cleaned"].dropna())
    common_ids = condition_ids & product_ids

    encoded = (
        encoded[encoded["NO_cleaned"].isin(common_ids)]
        .drop_duplicates("NO_cleaned", keep="first")
        .sort_values("NO_cleaned")
        .reset_index(drop=True)
    )
    yield_rows = (
        yield_rows[yield_rows["NO_cleaned"].isin(common_ids)]
        .drop_duplicates("NO_cleaned", keep="first")
        .sort_values("NO_cleaned")
        .reset_index(drop=True)
    )

    identifiers = encoded["NO_cleaned"].copy()
    if not identifiers.equals(yield_rows["NO_cleaned"]):
        raise RuntimeError("Condition and product experiment identifiers are not aligned")

    raw_features = encoded.drop(columns="NO_cleaned")
    feature_notes: list[dict] = []
    for column in raw_features.columns:
        numeric = pd.to_numeric(raw_features[column], errors="coerce")
        invalid = raw_features[column].notna() & numeric.isna()
        for position in np.flatnonzero(invalid.to_numpy()):
            feature_notes.append(
                {
                    "position": int(position),
                    "NO_cleaned": identifiers.iloc[int(position)],
                    "feature": column,
                    "raw_value": str(raw_features.iloc[int(position)][column]),
                    "numeric_prefix_used": numeric_prefix(raw_features.iloc[int(position)][column]),
                }
            )
    X = raw_features.apply(lambda column: column.map(numeric_prefix)).fillna(0.0)

    raw_targets = yield_rows[list(TARGETS)].fillna(0)
    target_notes: list[dict] = []
    for target in TARGETS:
        numeric = pd.to_numeric(raw_targets[target], errors="coerce")
        invalid = raw_targets[target].notna() & numeric.isna()
        for position in np.flatnonzero(invalid.to_numpy()):
            target_notes.append(
                {
                    "position": int(position),
                    "NO_cleaned": identifiers.iloc[int(position)],
                    "target": target,
                    "raw_value": str(raw_targets.iloc[int(position)][target]),
                    "numeric_prefix_used": numeric_prefix(raw_targets.iloc[int(position)][target]),
                }
            )
    y = raw_targets.apply(lambda column: column.map(numeric_prefix)).fillna(0.0)

    processed_conditions = pd.concat([identifiers, X], axis=1)
    processed_targets = pd.concat([identifiers, y], axis=1)
    processed_conditions.to_csv(output_dir / "processed_conditions_model.csv", index=False)
    processed_targets.to_csv(output_dir / "processed_targets_p0c_p9.csv", index=False)
    pd.DataFrame(
        feature_notes,
        columns=["position", "NO_cleaned", "feature", "raw_value", "numeric_prefix_used"],
    ).to_csv(output_dir / "normalized_feature_cells.csv", index=False)
    pd.DataFrame(
        target_notes,
        columns=["position", "NO_cleaned", "target", "raw_value", "numeric_prefix_used"],
    ).to_csv(output_dir / "normalized_target_cells.csv", index=False)

    audit = {
        "source_workbook": workbook.name,
        "source_workbook_sha256": sha256_file(workbook),
        "condition_sheet": condition_sheet,
        "product_sheet": product_sheet,
        "condition_sheet_shape": list(conditions.shape),
        "product_sheet_shape": list(products.shape),
        "encoded_condition_shape_before_constant_removal": encoded_shape,
        "removed_pre_match_constant_columns": removed_pre_match_constants,
        "model_matrix_shape": list(X.shape),
        "target_matrix_shape": list(y.shape),
        "common_experiment_count": len(common_ids),
        "condition_only_ids": sorted(condition_ids - product_ids),
        "product_only_ids": sorted(product_ids - condition_ids),
        "normalized_feature_cells": feature_notes,
        "normalized_target_cells": target_notes,
        "normalization_rule": (
            "Retain the leading numeric value in annotated cells. This encodes experiment 996 "
            "J_ratio='1+1' as 1.0, matching the best-supported historical reconstruction."
        ),
        "post_intersection_constant_dummy_columns_retained": True,
        "X_sha256": dataframe_digest(X),
        "y_sha256": dataframe_digest(y),
    }
    write_json(output_dir / "dataset_audit.json", audit)
    return X, y, identifiers, audit


def class_one_shap_values(model: DecisionTreeClassifier, X_test: pd.DataFrame) -> np.ndarray:
    values = shap.TreeExplainer(model).shap_values(X_test.values)
    if isinstance(values, list):
        return np.asarray(values[1] if len(values) > 1 else values[0])
    values = np.asarray(values)
    if values.ndim == 3:
        return values[:, :, 1] if values.shape[2] > 1 else values[:, :, 0]
    return values


def run_models(
    X: pd.DataFrame,
    y: pd.DataFrame,
    identifiers: pd.Series,
    output_dir: Path,
    skip_shap: bool,
) -> pd.DataFrame:
    y_class = y.apply(lambda values: (values > values.median()).astype(int))
    positions = np.arange(len(X))
    X_train, X_test, y_train, y_test, train_positions, test_positions = train_test_split(
        X,
        y_class,
        positions,
        test_size=0.2,
        random_state=42,
    )

    split = pd.DataFrame({"position": positions, "NO_cleaned": identifiers, "split": "train"})
    split.loc[test_positions, "split"] = "test"
    split.to_csv(output_dir / "train_test_split.csv", index=False)
    X_test_with_ids = pd.concat(
        [identifiers.iloc[test_positions].reset_index(drop=True).rename("NO_cleaned"), X_test.reset_index(drop=True)],
        axis=1,
    )
    X_test_with_ids.to_csv(output_dir / "test_features.csv", index=False)

    model_dir = output_dir / "models"
    shap_dir = output_dir / "shap"
    model_dir.mkdir(parents=True, exist_ok=True)
    if not skip_shap:
        shap_dir.mkdir(parents=True, exist_ok=True)

    metric_rows: list[dict] = []
    class_balance_rows: list[dict] = []
    prediction_rows: list[pd.DataFrame] = []

    for target in TARGETS:
        for split_name, values in (
            ("full", y_class[target]),
            ("train", y_train[target]),
            ("test", y_test[target]),
        ):
            counts = values.value_counts().to_dict()
            class_balance_rows.append(
                {
                    "target": target,
                    "split": split_name,
                    "median_yield": float(y[target].median()),
                    "class_0": int(counts.get(0, 0)),
                    "class_1": int(counts.get(1, 0)),
                }
            )

        search = GridSearchCV(
            DecisionTreeClassifier(random_state=42),
            PARAM_GRID,
            cv=5,
            scoring="accuracy",
            n_jobs=-1,
        )
        search.fit(X_train, y_train[target])
        model = search.best_estimator_
        model.fit(X_train, y_train[target])
        joblib.dump(model, model_dir / f"decision_tree_{target}.joblib")

        train_prediction = model.predict(X_train)
        test_prediction = model.predict(X_test)
        class_one_index = list(model.classes_).index(1)
        test_probability = model.predict_proba(X_test)[:, class_one_index]
        matrix = confusion_matrix(y_test[target], test_prediction, labels=[0, 1])

        row = {
            "target": target,
            "train_accuracy": float(accuracy_score(y_train[target], train_prediction)),
            "test_accuracy": float(accuracy_score(y_test[target], test_prediction)),
            "roc_auc_hard_label": float(roc_auc_score(y_test[target], test_prediction)),
            "roc_auc_probability": float(roc_auc_score(y_test[target], test_probability)),
            "cv_best_accuracy": float(search.best_score_),
            "max_depth": model.max_depth,
            "min_samples_split": model.min_samples_split,
            "min_samples_leaf": model.min_samples_leaf,
            "confusion_tn": int(matrix[0, 0]),
            "confusion_fp": int(matrix[0, 1]),
            "confusion_fn": int(matrix[1, 0]),
            "confusion_tp": int(matrix[1, 1]),
        }
        for metric_name, expected_value in EXPECTED_METRICS[target].items():
            row[f"expected_{metric_name}"] = expected_value
            row[f"matches_expected_{metric_name}"] = bool(
                np.isclose(row[metric_name], expected_value, rtol=0.0, atol=1e-12)
            )
        metric_rows.append(row)

        prediction_rows.append(
            pd.DataFrame(
                {
                    "target": target,
                    "position": test_positions,
                    "NO_cleaned": identifiers.iloc[test_positions].to_numpy(),
                    "observed_class": y_test[target].to_numpy(),
                    "predicted_class": test_prediction,
                    "predicted_probability_class_1": test_probability,
                }
            )
        )

        if not skip_shap:
            shap_values = class_one_shap_values(model, X_test)
            np.save(shap_dir / f"shap_values_class1_{target}.npy", shap_values)
            importance = pd.DataFrame(
                {
                    "feature": X_test.columns,
                    "mean_abs_shap_class_1": np.abs(shap_values).mean(axis=0),
                    "mean_shap_class_1": shap_values.mean(axis=0),
                    "tree_feature_importance": model.feature_importances_,
                }
            ).sort_values("mean_abs_shap_class_1", ascending=False)
            importance.to_csv(shap_dir / f"shap_importance_{target}.csv", index=False)

            shap.summary_plot(
                shap_values,
                X_test,
                feature_names=X_test.columns,
                plot_type="dot",
                max_display=50,
                show=False,
                rng=np.random.default_rng(42),
            )
            figure = plt.gcf()
            figure.set_size_inches(10, 12)
            figure.suptitle(f"SHAP values for {target}", y=1.0, fontsize=14)
            figure.tight_layout()
            figure.savefig(shap_dir / f"shap_summary_{target}.png", dpi=300, bbox_inches="tight")
            plt.close(figure)

    metrics = pd.DataFrame(metric_rows)
    metrics.to_csv(output_dir / "classification_metrics.csv", index=False)
    pd.DataFrame(class_balance_rows).to_csv(output_dir / "class_balance.csv", index=False)
    pd.concat(prediction_rows, ignore_index=True).to_csv(output_dir / "test_predictions.csv", index=False)
    return metrics


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    phase3_dir = script_dir.parent
    parser = argparse.ArgumentParser(description="Reproduce the manuscript-relevant P0C and P9 models.")
    parser.add_argument("--workbook", type=Path, default=phase3_dir / "\u6570\u636e.xlsx")
    parser.add_argument("--output-dir", type=Path, default=script_dir / "generated")
    parser.add_argument("--skip-shap", action="store_true")
    args = parser.parse_args()

    workbook = args.workbook.resolve()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    X, y, identifiers, audit = prepare_dataset(workbook, output_dir)
    metrics = run_models(X, y, identifiers, output_dir, args.skip_shap)

    environment = {
        "python": sys.version,
        "platform": platform.platform(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scikit_learn": sklearn.__version__,
        "shap": shap.__version__,
        "matplotlib": matplotlib.__version__,
        "joblib": joblib.__version__,
        "workbook_sha256": audit["source_workbook_sha256"],
    }
    write_json(output_dir / "environment.json", environment)

    match_columns = [column for column in metrics.columns if column.startswith("matches_expected_")]
    all_match = bool(metrics[match_columns].to_numpy().all())
    write_json(
        output_dir / "validation_summary.json",
        {
            "all_manuscript_metrics_match": all_match,
            "validated_targets": list(TARGETS),
            "comparison_tolerance": {"relative": 0.0, "absolute": 1e-12},
            "metric_note": (
                "roc_auc_hard_label reproduces the historical notebook calculation from model.predict; "
                "roc_auc_probability is the conventional probability-based ROC-AUC."
            ),
        },
    )

    print(metrics[["target", "train_accuracy", "test_accuracy", "roc_auc_hard_label", "roc_auc_probability"]])
    if not all_match:
        raise SystemExit("One or more manuscript-relevant metrics did not match the frozen expectation")


if __name__ == "__main__":
    main()
