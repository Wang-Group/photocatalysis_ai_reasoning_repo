# Release Manifest

This file summarizes the first curated release-copy pass.

## Included From Working Archive

- cleaned AI discussion HTML files from `AI dicussion/` -> `ai_discussion/`
- `Phase1-Initial/` canonical dataset -> `data/Phase1-Initial/`
- `Phase2-1-QD/` -> `data/Phase2-1-QD/`
- `Phase2-2-BO/` -> `data/Phase2-2-BO/`
- `Phase3-SHAP/` -> `data/Phase3-SHAP/`, organized as a focused P0/P9 analysis with the original run preserved in `original_run/`
- `BO-tert-butylamine/` -> `data/tert_butylamine_bo/`
- non-PDF files from `UV-Visible titration experiments and equilibrium constants/` -> `data/uvvis_titration/`
- `MS_raw_data_and_isotope_fits/MS_fit_results/` -> `data/ms_isotope_fits/MS_fit_results/`
- selected processed/code files from `F_NMR_Data_analysis/` -> `data/f_nmr_processed/`
- Figures 1-7 in manuscript order -> `figures/final_publication_assets/`; Figure 5 contains the UV-Vis and mass spectra, and Figure 6 covers substrate-specific adaptation.
- `figure5_redraw/` -> `figures/figure5_uv_ms_redraw/`
- selected figure-regeneration folders -> `figures/regeneration/`

## Excluded

- `00_current_submission/`
- manuscript/SI `.docx` files
- `AI dicussion/source/`
- third-party literature PDFs
- raw F-NMR `dataset/`
- raw MS vendor `.d` directories
- old manuscript archives
- generated document-check folders
- internal drafting and review notes
- full Z-drive figure snapshot and PowerPoint files

## License and Data Archive

- Analysis and figure-generation code: [MIT License](LICENSE). See [Licensing](README.md#licensing) for scope.
- Raw data: [Zenodo, DOI 10.5281/zenodo.20826345](https://doi.org/10.5281/zenodo.20826345) (CC BY 4.0).
