# Figure 6 Regeneration / Canonical Check

This folder stages the tert-butylamine data used for the manuscript Figure 6 comparison between Bayesian optimization (BO) and reasoning-guided optimization.

The source archive remains `../../BO-tert-butylamine/`. This folder copies only the manuscript-relevant CSV files so Figure 6 can be checked from a standalone location under `Figures/`.

## Canonical Data Copied Here

- `data/results.csv`
- `data/tert-Butylamine_initial_sampling.csv`
- `data/sampling_0.csv` through `data/sampling_8.csv`
- `data/reasoning_results_18.csv`

`sampling_9.csv` from the archive is intentionally not copied because it is a later additional BO output and is not part of the manuscript's 57-experiment count.

## Run

```powershell
python .\make_figure6_summary.py
```

The script uses only the Python standard library.

## Current Headline

The current data support the manuscript Figure 6 comparison:

- BO initial random sampling: `20` experiments, maximum yield `1%`
- BO-selected follow-up through `sampling_8`: `37` experiments
- BO manuscript total: `57` experiments, maximum yield `9%`
- Reasoning-guided tests: `18` experiments, maximum yield `51%`

## Outputs

- `output/figure6_claim_checks.csv`
- `output/figure6_benchmark_summary.csv`
- `output/figure6_bo_vs_reasoning_summary.svg`
- `output/figure6_regeneration_check.md`

The SVG is a compact data-check plot, not necessarily the final publication layout.
