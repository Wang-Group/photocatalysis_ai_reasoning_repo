# BO-tert-butylamine

This folder contains the tert-butylamine Bayesian optimization (BO) results corresponding to the BO part of the manuscript section **"Bayesian Refinement and Emergence of Optimization Limits"**.

## Folder structure

- Root folder: README plus the reasoning-guided result table.
- `data/`: archived original BO workflow and manuscript-related notebook.

## Root folder contents

The root folder no longer keeps a separate cleaned BO notebook or cleaned BO training tables. It currently contains:

- `reasoning_results_18.csv`: 18 reasoning-guided experiments corresponding to the manuscript discussion of the LLM-assisted reasoning strategy.
- `README.md`: description of the BO archive and experiment counting.

## `data/` contents

The `data/` subfolder preserves the original BO files and the manuscript-related BO notebook.

- `data/tert-Butylamine_Bayesian_opt_yj.ipynb`: original BO notebook used for manuscript-related figure generation.
- `data/tert-Butylamine_initial_sampling.csv`: original initial sampling table.
- `data/sampling_0.csv` to `data/sampling_9.csv`: original BO-selected experiment batches.
- `data/results.csv`: original BO results table.
- `data/*.xlsx`: archived spreadsheet exports associated with the original BO workflow.

## Experiment counting

The manuscript statement of **57 BO experiments** refers to the archived original BO workflow in `data/`:

- `data/tert-Butylamine_initial_sampling.csv` contains **20** initial random experiments.
- `data/sampling_0.csv` to `data/sampling_8.csv` contain **37** BO-selected follow-up experiments in total.
- Therefore, the manuscript count is **20 + 37 = 57** experiments.

`data/sampling_9.csv` is a later additional BO output and is **not** included in the manuscript's 57-experiment count.

## Notes

- The BO notebooks in this folder use `.csv` files as the active model inputs.
- The `.xlsx` files are preserved as archive/export copies rather than the main runtime inputs.
- `reasoning_results_18.csv` is a reasoning-guided result table, not the BO training table.
- The manuscript-consistent BO result table is `data/results.csv`.
