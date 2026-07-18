from __future__ import annotations

import json
import platform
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


ROOT = Path(__file__).resolve().parent
INPUT_DIR = ROOT / "model_inputs"
OUTPUT_DIR = ROOT / "outputs"
TARGETS = ("P0", "P9")
PARAM_GRID = {
    "max_depth": [10, 20, 30, 40, 50],
    "min_samples_split": [2, 5, 10],
    "min_samples_leaf": [1, 2, 5, 10],
}
MANUSCRIPT_LABELS = {
    "P0": {
        "B_ratio": "Amine loading",
        "G_G0": "No added oxidant",
        "G_ratio": "Oxidant loading",
        "C_C3": "PS 3",
    },
    "P9": {
        "C_C3": "PS 3",
        "C_C2": "PS 2",
        "C_C4": "PS 4",
        "H_ratio": "Nickel loading",
    },
}


def class_one_shap_values(model: DecisionTreeClassifier, X_test: pd.DataFrame) -> np.ndarray:
    values = shap.TreeExplainer(model).shap_values(X_test.values)
    if isinstance(values, list):
        return np.asarray(values[1] if len(values) > 1 else values[0])
    values = np.asarray(values)
    if values.ndim == 3:
        return values[:, :, 1] if values.shape[2] > 1 else values[:, :, 0]
    return values


def plot_top_four(
    target: str,
    shap_values: np.ndarray,
    X_test: pd.DataFrame,
    top_indices: np.ndarray,
) -> None:
    feature_codes = X_test.columns[top_indices]
    labels = [MANUSCRIPT_LABELS[target].get(code, code) for code in feature_codes]
    selected_values = shap_values[:, top_indices]
    selected_features = X_test.iloc[:, top_indices].copy()
    selected_features.columns = labels

    shap.summary_plot(
        selected_values,
        selected_features,
        feature_names=labels,
        plot_type="dot",
        max_display=4,
        show=False,
        plot_size=(6.2, 3.4),
        rng=np.random.default_rng(42),
    )
    figure = plt.gcf()
    axis = plt.gca()
    axis.set_title(f"SHAP analysis of {target} formation", fontsize=13, pad=10)
    axis.set_xlabel("SHAP value (impact on model output)", fontsize=11)
    axis.tick_params(axis="both", labelsize=10)
    figure.savefig(OUTPUT_DIR / f"shap_top4_{target}.png", dpi=300, bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    matplotlib.rcParams.update(
        {
            "font.family": "Arial",
            "font.size": 10,
            "axes.linewidth": 1.0,
            "savefig.facecolor": "white",
        }
    )
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    model_dir = OUTPUT_DIR / "models"
    model_dir.mkdir(parents=True, exist_ok=True)

    conditions = pd.read_csv(INPUT_DIR / "condition_descriptors.csv")
    targets = pd.read_csv(INPUT_DIR / "product_targets.csv")
    if not conditions["NO"].astype(str).equals(targets["NO"].astype(str)):
        raise ValueError("Condition and target experiment identifiers are not aligned")

    identifiers = conditions["NO"].astype(str)
    X = conditions.drop(columns="NO")
    y = targets[list(TARGETS)]
    y_class = y.apply(lambda values: (values > values.median()).astype(int))

    positions = np.arange(len(X))
    X_train, X_test, y_train, y_test, _, test_positions = train_test_split(
        X,
        y_class,
        positions,
        test_size=0.2,
        random_state=42,
    )

    metric_rows: list[dict] = []
    top_feature_rows: list[dict] = []
    prediction_rows: list[pd.DataFrame] = []

    for target in TARGETS:
        search = GridSearchCV(
            estimator=DecisionTreeClassifier(random_state=42),
            param_grid=PARAM_GRID,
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
        metric_rows.append(
            {
                "target": target,
                "train_accuracy": float(accuracy_score(y_train[target], train_prediction)),
                "test_accuracy": float(accuracy_score(y_test[target], test_prediction)),
                "roc_auc_hard_label": float(roc_auc_score(y_test[target], test_prediction)),
                "roc_auc_probability": float(roc_auc_score(y_test[target], test_probability)),
                "max_depth": model.max_depth,
                "min_samples_split": model.min_samples_split,
                "min_samples_leaf": model.min_samples_leaf,
                "confusion_tn": int(matrix[0, 0]),
                "confusion_fp": int(matrix[0, 1]),
                "confusion_fn": int(matrix[1, 0]),
                "confusion_tp": int(matrix[1, 1]),
            }
        )

        prediction_rows.append(
            pd.DataFrame(
                {
                    "target": target,
                    "NO": identifiers.iloc[test_positions].to_numpy(),
                    "observed_class": y_test[target].to_numpy(),
                    "predicted_class": test_prediction,
                    "predicted_probability_class_1": test_probability,
                }
            )
        )

        shap_values = class_one_shap_values(model, X_test)
        mean_abs_shap = np.abs(shap_values).mean(axis=0)
        top_indices = np.argsort(mean_abs_shap)[::-1][:4]
        for rank, feature_index in enumerate(top_indices, start=1):
            feature_code = X_test.columns[feature_index]
            top_feature_rows.append(
                {
                    "target": target,
                    "rank": rank,
                    "feature_code": feature_code,
                    "manuscript_label": MANUSCRIPT_LABELS[target].get(feature_code, feature_code),
                    "mean_abs_shap_class_1": float(mean_abs_shap[feature_index]),
                    "mean_shap_class_1": float(shap_values[:, feature_index].mean()),
                }
            )
        plot_top_four(target, shap_values, X_test, top_indices)

    pd.DataFrame(metric_rows).to_csv(OUTPUT_DIR / "model_performance.csv", index=False)
    pd.DataFrame(top_feature_rows).to_csv(OUTPUT_DIR / "top4_shap_features.csv", index=False)
    pd.concat(prediction_rows, ignore_index=True).to_csv(OUTPUT_DIR / "test_predictions.csv", index=False)
    (OUTPUT_DIR / "environment.json").write_text(
        json.dumps(
            {
                "python": sys.version,
                "platform": platform.platform(),
                "numpy": np.__version__,
                "pandas": pd.__version__,
                "scikit_learn": sklearn.__version__,
                "shap": shap.__version__,
                "matplotlib": matplotlib.__version__,
                "joblib": joblib.__version__,
                "train_test_split": "80/20",
                "random_state": 42,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    print(pd.DataFrame(metric_rows)[["target", "train_accuracy", "test_accuracy"]])
    print(pd.DataFrame(top_feature_rows)[["target", "rank", "feature_code", "manuscript_label"]])


if __name__ == "__main__":
    main()
