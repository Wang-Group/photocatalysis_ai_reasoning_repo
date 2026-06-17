# Phase 2-2 BO

This folder contains the canonical merged cumulative table for the tetrahydroisoquinoline reaction together with one archived batch-1 BO provenance example.

- `Tetrahydroisoquinoline_ratio.xlsx` is the canonical merged cumulative table.
- Row count: `735`
- This file includes the full cumulative dataset, not only BO rows.
- Manuscript and archived Chinese dataset-note cross-check:
  - Phase 1 initial data: `334` rows
  - Phase 2-1 QD additions: `182` rows
  - Later optimization-stage entries: `219` rows
- Within the final `219` rows, the breakdown is:
  - `98` Latin hypercube sampling rows
  - `108` BO rows
  - `13` manually added rows
- Total BO rounds in this stage: `16`
  - `9` rounds for `P0`
  - `5` rounds for joint `P14/P10`
  - `2` rounds for `P14` only

## Batch 1 Example

The `example-batch1` folder keeps the minimal provenance files for the first BO batch:

- `P0.xlsx` is the historical pre-batch-1 BO training table.
- `fast_ml_pre_B1_4c71994.ipynb` is the historical notebook.
- In that original state, the notebook saved its output as `test1.xlsx`.
- `BATCH_1_049b1b5.xlsx` is the preserved archived batch-1 proposal file kept here for provenance.

For the `J0` setting, the reaction is treated as not using `J`. Because of that convention, the merged ratio table records `J_ratio = 0` for `J0` entries, even if the archived proposal file shows a nominal design-space `J_ratio` value.
