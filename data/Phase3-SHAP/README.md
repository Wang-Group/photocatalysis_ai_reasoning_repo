# Phase 3 decision-tree and SHAP analysis

This folder contains the source workbook, historical notebook, and focused
publication-facing reproduction of the P0C and P9 classifier/SHAP analyses.

## Authoritative source

Use `数据.xlsx` for all analytical work. Its SHA-256 hash for this release is:

```text
5ebfd5edea6dc0c2180d9d3c19b9432ee17dbdf3b4947c9fc4916eed880944a4
```

`data-en.xlsx` is retained only as a historical translation. It contains 16
cells in `Overall Yield` that differ from the authoritative workbook, including
15 nonzero values replaced by zero, and must not be used for model fitting.

## Recommended reproduction

Run the focused analysis from `reproduction/`:

```powershell
cd reproduction
python -m pip install -r requirements.txt
python reproduce_p0c_p9.py
```

The checked-in `reproduction/reference_outputs/` directory contains the
validated release run. The script reproduces the manuscript-relevant stored
metrics exactly:

| Target | Train accuracy | Test accuracy | Historical hard-label AUC |
|---|---:|---:|---:|
| P0C | 0.9098 | 0.9115 | 0.9023 |
| P9 | 0.7948 | 0.7865 | 0.7854 |

The package also reports conventional probability ROC-AUC values, saves the
model-ready matrix and split assignments, and preserves the fitted models,
numerical SHAP arrays, importance tables, and regenerated beeswarm plots.

## Historical notebook

`raw_data_analysis.ipynb` preserves the original exploratory analysis and its
stored figures. It is retained for provenance, but it is not the recommended
execution entry point because its visible cells do not record all historical
cleaning steps and some outputs came from different in-memory data states.

The focused reproduction documents those ambiguities explicitly. It does not
claim exact recovery of every historical SHAP value; it demonstrates exact
recovery of the P0C/P9 classifier metrics and stable principal feature
attributions.
