# Canonical Dataset Policy

Use the non-`Figures` workbooks below as the canonical data sources for analysis and manuscript/figure regeneration.

## Canonical Workbooks

| Role | Workbook | Rows | Notes |
| --- | --- | ---: | --- |
| Phase 1 / initial | `Phase1-Initial/Tetrahydroisoquinoline.xlsx` | 334 | Correct final-analysis Phase 1 table. It is the corrected first 334-row block from the QD workbook. |
| Phase 2-1 QD | `Phase2-1-QD/Tetrahydroisoquinoline.xlsx` | 516 | Correct final-analysis QD table: 334 Phase 1 rows plus 182 QD-added experiments. |
| Phase 2-2 BO | `Phase2-2-BO/Tetrahydroisoquinoline_ratio.xlsx` | 735 | Correct final ratio-format BO/final table. |
| Overall canonical final | `Tetrahydroisoquinoline_ratio.xlsx` | 735 | Overall workbook for final analyses and figures. Table content matches `Phase2-2-BO/Tetrahydroisoquinoline_ratio.xlsx`. |

## Relationship Summary

- `Phase1-Initial/Tetrahydroisoquinoline.xlsx` matches the first 334 rows of `Phase2-1-QD/Tetrahydroisoquinoline.xlsx`.
- `Phase2-1-QD/example-batch1/Tetrahydroisoquinoline(MAP_Elites_1).xlsx` is retained for first-batch DoE reproduction provenance. Its condition keys match the Phase 1 table, but it preserves the historical P2/P3 assignments.
- `Phase2-2-BO/Tetrahydroisoquinoline_ratio.xlsx` and `Tetrahydroisoquinoline_ratio.xlsx` are exact normalized table duplicates.
- Both the 334-row Phase 1 table and the 516-row QD table are condition-key subsets of the 735-row final table using `NO/A/B/C/D/E/F/G/H/I/J`.
- The QD table is not a full product-value subset of the 735-row final table because the final workbook uses the final ratio-format product columns and adjusted final values.

## Figures Folder

Treat `Figures/` as archival plotting/reproducibility material only. Do not use workbooks inside `Figures/` as canonical data unless a specific task explicitly asks to inspect or regenerate old figure artifacts.

## P2/P3 Note

P2 was considered during early analysis but is not valid in the final analysis. The canonical current working files above should be used for analysis. Older/staged files under `Figures/` and the first-batch DoE reproduction file may carry alternate P2/P3 assignments and should not override these canonical workbooks.

For provenance, the former 516-row copy of `Phase1-Initial/Tetrahydroisoquinoline.xlsx` was backed up as `Phase1-Initial/Tetrahydroisoquinoline_516row_QD_duplicate_backup_20260504.xlsx`.
