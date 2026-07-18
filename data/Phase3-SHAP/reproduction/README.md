# P0C and P9 classifier/SHAP reproduction

This package provides a focused, publication-facing reconstruction of the two
decision-tree classifiers used for the manuscript interpretation: productive
C-N coupling (`P0C`) and protodebromination (`P9`). The authoritative input is
the Chinese workbook one directory above this folder. The historical notebook
is retained separately as provenance, not as the recommended executable entry
point.

## Reproduced results

| Target | Train accuracy | Test accuracy | Historical hard-label AUC | Probability ROC-AUC |
|---|---:|---:|---:|---:|
| P0C | 0.9098 | 0.9115 | 0.9023 | 0.9744 |
| P9 | 0.7948 | 0.7865 | 0.7854 | 0.8153 |

The train accuracy, test accuracy, and historical hard-label AUC reproduce the
stored notebook values exactly. The probability ROC-AUC values are additionally
reported because they are the conventional form of ROC-AUC.

The principal SHAP conclusions are stable: amine loading and oxidant-related
features lead the P0C model, while `C_C3`, `C_C2`, and `C_C4` are the three
leading P9 features. Exact recovery of every historical SHAP value is not
claimed because the original notebook did not save its model objects or SHAP
arrays. This package saves both for the new frozen reconstruction.

## Run

Python 3.13 is recommended. Install the pinned environment and run:

```powershell
python -m pip install -r requirements.txt
python reproduce_p0c_p9.py
```

Fresh files are written to `generated/`. The checked-in `reference_outputs/`
directory records the validated release run.

## Preserved behavior

The script follows the historical workflow:

- one-hot encoding of categorical condition columns A-J;
- removal of invariant columns before experiment-number intersection;
- alternating chemical-shift/yield rows in the product sheet;
- experiment-number intersection, first-occurrence deduplication, and string sorting;
- median-binarized targets;
- an 80/20 train/test split with `random_state=42`;
- five-fold grid search of decision-tree hyperparameters;
- class-1 TreeExplainer SHAP values over the test set.

The current workbook contains an annotated `J_ratio` value of `1+1` for
experiment 996. The reconstruction retains its leading numeric value (`1.0`),
which produced the closest overall agreement with the surviving notebook
outputs. This choice does not change the reproduced P0C or P9 metrics, but it is
recorded explicitly in `dataset_audit.json`.

## Reference outputs

The release outputs include:

- the processed model matrix and P0C/P9 target table;
- train/test assignments and test predictions;
- fitted decision-tree models;
- complete metrics and class balances;
- numerical class-1 SHAP arrays and feature-importance tables;
- regenerated SHAP beeswarm plots;
- input hash, environment versions, and a validation summary.

The English workbook in the parent folder is retained only as a historical
translation. It contains altered yield cells and must not be used as the
analytical source.
