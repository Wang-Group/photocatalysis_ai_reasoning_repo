# Figure 4 Regeneration / Canonical Check

This folder is a fresh Figure 4 staging area built from the current canonical workbooks.

## Canonical Data Copied Here

- `data/phase1_initial_final_analysis_334.xlsx`
- `data/phase2_qd_final_analysis_516.xlsx`
- `data/phase2_bo_final_analysis_735.xlsx`
- `data/overall_Tetrahydroisoquinoline_ratio_735.xlsx`

The control/wavelength workbooks are copied from `../MLData/control experiment/` using ASCII aliases for easier scripting.

## Run

```powershell
python .\audit_figure4_canonical.py
python .\make_figure4_upper_panels.py
python .\make_figure4_sankey_legacy_strict.py
python .\make_figure4_formation_percentage_new_data.py
python .\make_figure4_formation_percentage_legacy_strict.py
python .\make_figure4_formation_yield_legacy_strict.py
```

## Current Headline

The Phase 1/QD/BO progression in the manuscript is supported by the current canonical data:

- Phase 1: `334` rows, `5` P0-positive rows, max P0 `2.3%`
- QD: `516` rows, `182` added rows, `73` P0-positive rows, max P0 `17.0%`
- BO/final: `735` rows, max P0 `28.8%`, supporting the manuscript's `29%`

The `95%` optimized/wavelength value is present in the copied wavelength workbook. In the current SI control table, the closely related `98%` additive-free condition and the `53%` air/non-degassed condition are reported as Figure S87 entries 1 and 5, respectively. The staged wavelength heatmap itself does not contain the `53%` air/non-degassed comparison as a `P0 = 0.53` cell, so that comparison should be cited from the SI/control table rather than from the staged wavelength heatmap alone.

## Upper-Panel Redraw

The upper analytical panels have been regenerated with the legacy style from `../MLData/random sampling/sankey.ipynb`, but with the current canonical data staged here.

Key outputs:

- `output/figure4A_initial_sankey.svg`
- `output/figure4_initial_to_ga_product_overlay.svg`
- `output/figure4_ga_to_bo_product_overlay.svg`
- `output/figure4_upper_redraw_combined.svg`
- `output/figure4_stage_product_stats_P0_P7_P9.csv`
- `output/figure4_upper_panels_redraw_summary.md`
- `output/figure4A_initial_sankey_legacy_strict.html`
- `output/figure4_formation_percentage_overlay_new_data.svg`
- `output/figure4_formation_percentage_new_data.csv`
- `output/figure4_formation_percentage_initial_to_ga_all_products_legacy_strict.svg`
- `output/figure4_formation_percentage_ga_to_bo_all_products_legacy_strict.svg`
- `output/figure4_formation_percentage_initial_sampling_p0_p1_p7_p8_p9_p11_legacy_style.svg`
- `output/figure4_formation_percentage_initial_to_ga_legacy_strict.svg`
- `output/figure4_formation_percentage_ga_to_bo_legacy_strict.svg`
- `output/figure4_formation_percentage_legacy_strict_stats.csv`
- `output/figure4_formation_yield_initial_to_ga_all_products_legacy_strict.svg`
- `output/figure4_formation_yield_ga_to_bo_all_products_legacy_strict.svg`
- `output/figure4_formation_yield_initial_to_ga_p0_p1_p7_p8_p9_p11_legacy_style_clean.svg`
- `output/figure4_formation_yield_ga_to_bo_p0_p1_p7_p8_p9_p11_legacy_style_clean.svg`
- `output/figure4_formation_yield_legacy_strict_stats.csv`

Notes on the old plotting code are in `legacy_plotting_code_notes.md`.

## Aspect Ratios

The current exported Figure 4 panels use the old notebook/reference ratios:

- Sankey: `1896 x 938`, ratio `2.0213`
- Standalone formation percentage: square, matching old `product_formation_histogram_horizontal.png`
- Formation percentage overlays: ratio `1.406`
- Combined formation/yield Initial -> GA/QD: ratio `1003 / 580 = 1.7293`
- Combined formation/yield GA/QD -> BO: ratio `989 / 580 = 1.7052`

The focused product set for the current manuscript text is `P0`, `P1`, `P7`, `P8`, `P9`, and `P11`.
