# Legacy Figure 4 Plotting Code Notes

These notes identify the old plotting code under `Figures/MLData` that informed the regenerated Figure 4 upper panels.

## Main Legacy Source

`Figures/MLData/random sampling/sankey.ipynb`

- Cell 0 builds the old Sankey plot:
  - input: `./Tetrahydroisoquinoline.xlsx`
  - rows: first 334 rows
  - columns: `C` through `J`
  - `OY` is ignored
  - node/link colors follow a darkened rainbow gradient by reagent dimension
  - output: `sankey_rainbow_darker_noOY.html`
- Cells 1-5 build product formation/yield plots:
  - formation percentage = non-empty product cells / total rows
  - highest yield = max product value, converted to percent if stored as fraction
  - visual style = horizontal overlay bars, gray background for earlier data and blue overlay for later data
  - key outputs include `product_formation_overlay_horizontal.png`, `product_highest_yield_overlay_percentage.png`, and `product_old_vs_new_comparison.png`
- Cell 6 builds a top-P0 reagent heatmap from the old final workbook.

## Related Legacy Sources

`Figures/MLData/QD/analysis/analysis.ipynb`

- Contains MAP-Elites/QD batch logic and batch-yield plotting utilities.
- Useful for understanding the GA/QD provenance, but the Figure 4 upper-panel redraw uses the current canonical QD workbook instead of archived `Figures` data.

`Figures/MLData/control experiment/data_analysis.ipynb`

- Contains the lower-panel heatmap/control/wavelength plotting code.
- This matches the part the user said should probably not be redrawn now.

`Figures/MLData/regression model/2_P0_Batch/data_analysis.ipynb`

- Contains related P0/P14 heatmap and regression-stage plotting code.
- Useful for lower-panel/control-style plots, not for the current upper-panel redraw.

## Regeneration Decision

The new script `make_figure4_upper_panels.py` borrows the legacy plotting grammar but reads only the staged canonical data in `Figures/Figure4_regeneration/data`:

- `phase1_initial_final_analysis_334.xlsx`
- `phase2_qd_final_analysis_516.xlsx`
- `phase2_bo_final_analysis_735.xlsx`

This keeps the visual style close to the old Figure 4 while avoiding the archived data conflicts under `Figures/MLData`.
