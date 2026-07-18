# Phase 3 machine-learning analysis

This folder contains the focused decision-tree and SHAP analysis used for the
P0 product and P9 debromination pathway in Figure 4C.

## Model performance

The classifiers use median-binarized product outcomes, an 80/20 train/test
split (`random_state = 42`), and five-fold grid search of decision-tree
hyperparameters.

| Target | Train accuracy | Test accuracy |
|---|---:|---:|
| P0 | 0.910 | 0.912 |
| P9 | 0.795 | 0.786 |

## Four leading SHAP features

| Target | Rank | Model feature | Manuscript label |
|---|---:|---|---|
| P0 | 1 | `B_ratio` | Amine loading |
| P0 | 2 | `G_G0` | No added oxidant |
| P0 | 3 | `G_ratio` | Oxidant loading |
| P0 | 4 | `C_C3` | PS 3 |
| P9 | 1 | `C_C3` | PS 3 |
| P9 | 2 | `C_C2` | PS 2 |
| P9 | 3 | `C_C4` | PS 4 |
| P9 | 4 | `H_ratio` | Nickel loading |

These features support the manuscript interpretation that amine loading and
oxidant selection are associated with productive P0 formation, whereas P9
formation is strongly associated with the identity of the component initially
encoded as a putative photosensitizer or photochemical additive.

## Files

- `model_inputs/condition_descriptors.csv`: one-hot-encoded categorical descriptors and loading variables.
- `model_inputs/product_targets.csv`: aligned P0 and P9 product outcomes.
- `analyze_p0_p9_shap.py`: decision-tree training and four-feature SHAP analysis.
- `outputs/model_performance.csv`: classifier metrics and confusion matrices.
- `outputs/top4_shap_features.csv`: ranked SHAP importance values and manuscript labels.
- `outputs/shap_top4_P0.png` and `outputs/shap_top4_P9.png`: four-feature SHAP plots.
- `original_run/`: original notebook and associated source workbooks.

## Run

```powershell
python -m pip install -r requirements.txt
python analyze_p0_p9_shap.py
```
