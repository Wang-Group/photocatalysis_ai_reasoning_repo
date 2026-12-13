# A Human–AI-Guided Robotic Workflow for Optimizing Nickel-Catalyzed Photochemical C–N Coupling

This repository contains the reaction data, analysis code, figure-generation files, and human–AI discussion records for the manuscript. The data document the optimization of a model C–N coupling, the spectroscopic investigation of thioxanthone’s role under blue light, and the adaptation of reaction conditions to other amines.

The manuscript's [original data archive is available on Zenodo](https://doi.org/10.5281/zenodo.20826345). This Git repository contains the files used for analysis and figure generation; it excludes large raw instrument folders, third-party literature PDFs, manuscript Word drafts, and raw browser exports.

## Related Repository

Robotic platform hardware-control code is available at [YeYXYeY/photocatalysis_ai_reasoning_hardware_control](https://github.com/YeYXYeY/photocatalysis_ai_reasoning_hardware_control).

## Licensing

The original analysis and figure-generation code in this repository, including code in notebooks, is released under the [MIT License](LICENSE). This license does not cover datasets, figure assets, or human–AI discussion records.

The [raw data archived on Zenodo](https://doi.org/10.5281/zenodo.20826345) are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [robot control software](https://github.com/YeYXYeY/photocatalysis_ai_reasoning_hardware_control/blob/main/LICENSE) has its own license.

## Contact

For questions about the manuscript or repository, contact:

- Cheng Wang: [wangchengxmu@xmu.edu.cn](mailto:wangchengxmu@xmu.edu.cn)
- Yibin Jiang: [yibinjiang@xmu.edu.cn](mailto:yibinjiang@xmu.edu.cn)

## Repository Contents

- `data/Phase1-Initial/` - initial exploration table for the THIQ model reaction.
- `data/Phase2-1-QD/` - quality-diversity exploration table and batch-1 provenance example.
- `data/Phase2-2-BO/` - Bayesian optimization cumulative table and batch-1 provenance example.
- `data/Phase3-SHAP/` - focused P0/P9 decision-tree and four-feature SHAP analysis, with the original analysis run archived separately.
- `data/tert_butylamine_bo/` - separate experiment tables for fixed-space BO and for refinement of the condition transferred from aniline to tert-butylamine.
- `data/uvvis_titration/` - Ni/LiCl/THIQ UV-Vis titration workbook, fitting script, and generated fit summaries.
- `data/uvvis_20260622_itx_licl_controls/` - raw/exported UV-Vis controls and photos for ITX/LiCl/B1 irradiation experiments supporting SI Figures S101-S103.
- `data/ms_isotope_fits/` - processed ESI-MS isotope-fit outputs.
- `data/f_nmr_processed/` - processed F-NMR output table and analysis code; raw spectra are excluded from Git.
- `figures/final_publication_assets/` - Figures 1-7 in manuscript order, with PNGs for all seven figures and editable SVGs for Figures 3-7.
- `figures/figure5_uv_ms_redraw/` - Figure 5 UV-Vis/MS redraw workflow, raw UV-Vis archive, derived plot data, and exported assets.
- `figures/regeneration/` - figure-regeneration scripts and source data for selected figures.
- `ai_discussion/` - HTML exports of the [GPT discussion](ai_discussion/GPT_discussion.html) and [Doubao discussion](ai_discussion/Doubao_photocatalysis_debromination_discussion.html).

## Reproducing Key Analyses

Use Python 3.10 or newer. A minimal shared environment is:

```powershell
python -m pip install -r requirements.txt
```

### UV-Vis Titration

```powershell
cd data\uvvis_titration
python analyze_ni_li_thiq_uvvis.py
```

This regenerates the UV-Vis fitting report, model-comparison tables, species distribution table, fitted component spectra, and summary figure.

**Figure 5C.** For parsimony (Occam's razor), we used an apparent 1:2 Ni:B1 model to illustrate the rise of the bis-B1 component. Both the 1:2 and 1:3 fits place this component in the majority at 36 equivalents of B1. The 93% value in Figure 5C is specific to the 1:2 model. The [full comparison](data/uvvis_titration/README.md#interpretation-notes) shows why the 1:3 model fits the spectra better.

### F-NMR Processing

The processed output `data/f_nmr_processed/result.xlsx` is included. The full raw spectra dataset is not included in this Git repo because it is large; see `DATA_AVAILABILITY.md`.

If the raw spectra are restored into `data/f_nmr_processed/dataset/`, the workflow can be rerun with:

```powershell
cd data\f_nmr_processed
python run_f_nmr_analysis.py
```

### Reaction Optimization Tables

The canonical reaction tables are:

- `data/Phase1-Initial/Tetrahydroisoquinoline.xlsx`
- `data/Phase2-1-QD/Tetrahydroisoquinoline.xlsx`
- `data/Phase2-2-BO/Tetrahydroisoquinoline_ratio.xlsx`

The accompanying READMEs document row counts and dataset provenance.

### P0/P9 Decision-Tree and SHAP Analysis

The Phase 3 analysis used for Figure 4C is:

```powershell
cd data\Phase3-SHAP
python -m pip install -r requirements.txt
python analyze_p0_p9_shap.py
```

The folder contains aligned model inputs, classifier performance for P0 and P9,
ranked SHAP importance values, and four-feature SHAP plots using the labels shown
in the manuscript.

The original analysis notebook and associated workbooks are preserved in:

```text
data/Phase3-SHAP/original_run/
```

### Figure 5 Redraw

Final exported Figure 5 assets and derived fit/plot-data files are included in:

```text
figures/figure5_uv_ms_redraw/
```

Run `python figures/figure5_uv_ms_redraw/generate_figure5_publication.py` from the repository root to regenerate the UV-Vis and mass spectra, including the 650-800 nm inset in panel E. The script uses the supplied `UV.zip` by default. To use another archive, set `UV_ZIP` to its path. The exports are written to the redraw folder.

## Release Notes

- No manuscript or SI `.docx` files are included.
- No raw `.mhtml` AI exports are included; only cleaned HTML discussion archives are included.
- Third-party literature PDFs are not included.

## Provenance

This curated release repo was created from the authors' local working archive.

See `DATA_AVAILABILITY.md` for included/excluded data decisions.
