# BO Batch 1 Example

This folder keeps the provenance files for BO batch 1.

- `P0.xlsx`
  - Pre-batch-1 BO training table
  - `60` rows
- `fast_ml_pre_B1_4c71994.ipynb`
  - Historical pre-batch-1 BO notebook extracted from commit `4c71994` in `reactivity_optimizer`
  - In that original state, the notebook saved its output as `test1.xlsx`
- `BATCH_1_049b1b5.xlsx`
  - Archived `7`-row batch-1 BO proposal file
  - This is the preserved batch-1 output in this folder, even though the original notebook wrote `test1.xlsx`

Notes:

- `P0.xlsx` matches the historical pre-batch-1 `P0.xlsx`.
- The historical notebook originally wrote the batch-1 proposals to `test1.xlsx`; here that archived output is kept as `BATCH_1_049b1b5.xlsx` for clarity and provenance.
- For `J0`, the reaction is treated as not using `J`.
- Because of that convention, the merged ratio table records `J_ratio = 0` for `J0` entries.
- This is why the archived batch-1 proposal file can show `J0` with a nominal `J_ratio` value from the design space, while the final merged ratio table records that same condition with `J_ratio = 0`.
- Exact reruns remain package-version sensitive, especially for `lazypredict` and `scikit-learn`.
