# Phase 2-1 QD

This folder contains the cumulative QD dataset and one minimal example that reproduces QD batch 1 from the phase-1 table.

- `Tetrahydroisoquinoline.xlsx` is the cumulative QD table after all QD batches.
- Row count: `516`
- Manuscript cross-check: `516 - 334 = 182` additional QD experiments beyond phase 1.
- `P0`-positive rows: `73`

## Batch 1 Example

The `example-batch1` folder keeps one archival output and one cleaned reproduction script.

- `example-batch1/MAP_Elites_1.csv` is the archived batch-1 QD candidate list with `26` proposed experiments.
- `example-batch1/generate_batch1_qd.py` reproduces the same candidate list from the phase-1 table using the original MAP-Elites sampling logic with relative paths only.

Run from this folder:

```powershell
python .\example-batch1\generate_batch1_qd.py
```

The script reads the archived batch-1 input table:

- `example-batch1/Tetrahydroisoquinoline(MAP_Elites_1).xlsx`

and writes:

- `example-batch1/MAP_Elites_1_reproduced.csv`

It also compares the reproduced file against the archived `example-batch1/MAP_Elites_1.csv`.

The intermediate cumulative tables used during QD development remain in the raw archive and are not duplicated here.
