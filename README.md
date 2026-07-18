# Human-AI-Guided Robotic Optimization Reveals Low-Valent Nickel Stabilization by a Thioxanthone Additive in Photocatalytic C‒N Coupling

This repository contains curated data, analysis code, figure-generation files, and cleaned AI-discussion provenance for the manuscript titled "Human-AI-Guided Robotic Optimization Reveals Low-Valent Nickel Stabilization by a Thioxanthone Additive in Photocatalytic C‒N Coupling."

This is a release-oriented subset of the working archive. Large raw instrument folders, third-party literature PDFs, manuscript Word drafts, and raw browser exports are intentionally excluded.

## Related Repository

Robotic platform hardware-control code is available at [YeYXYeY/photocatalysis_ai_reasoning_hardware_control](https://github.com/YeYXYeY/photocatalysis_ai_reasoning_hardware_control).

## Contact

For questions about the manuscript or repository, contact:

- Cheng Wang: [wangchengxmu@xmu.edu.cn](mailto:wangchengxmu@xmu.edu.cn)
- Yibin Jiang: [yibinjiang@xmu.edu.cn](mailto:yibinjiang@xmu.edu.cn)

## Repository Contents

- `data/Phase1-Initial/` - initial exploration table for the THIQ model reaction.
- `data/Phase2-1-QD/` - quality-diversity exploration table and batch-1 provenance example.
- `data/Phase2-2-BO/` - Bayesian optimization cumulative table and batch-1 provenance example.
- `data/Phase3-SHAP/` - authoritative SHAP/modeling workbook, historical notebook, and reproducible P0C/P9 release analysis.
- `data/tert_butylamine_bo/` - tert-butylamine BO and reasoning-guided experiment tables.
- `data/uvvis_titration/` - Ni/LiCl/THIQ UV-vis titration workbook, fitting script, and generated fit summaries.
- `data/uvvis_20260622_itx_licl_controls/` - raw/exported UV-vis controls and photos for ITX/LiCl/B1 irradiation experiments supporting SI Figures S101-S103.
- `data/ms_isotope_fits/` - processed ESI-MS isotope-fit outputs.
- `data/f_nmr_processed/` - processed F-NMR output table and analysis code; raw spectra are excluded from Git.
- `figures/final_publication_assets/` - selected final figure assets copied from the synchronized publication-figure snapshot.
- `figures/figure5_uv_ms_redraw/` - Figure 5 UV-vis/MS redraw workflow, raw UV-vis archive, derived plot data, and exported assets.
- `figures/regeneration/` - figure-regeneration scripts and source data for selected figures.
- `ai_discussion/` - cleaned AI discussion HTML provenance files.

## Reproducing Key Analyses

Use Python 3.10 or newer. A minimal shared environment is:

```powershell
python -m pip install -r requirements.txt
```

### UV-vis Titration

```powershell
cd data\uvvis_titration
python analyze_ni_li_thiq_uvvis.py
```

This regenerates the UV-vis fitting report, model-comparison tables, species distribution table, fitted component spectra, and summary figure.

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

### Decision-Tree and SHAP Analysis

The recommended publication-facing workflow is:

```powershell
cd data\Phase3-SHAP\reproduction
python -m pip install -r requirements.txt
python reproduce_p0c_p9.py
```

This reproduces the stored P0C and P9 classifier metrics, regenerates their
SHAP analyses, and writes a complete audit trail to `generated/`. Validated
release outputs are checked in under `reference_outputs/`.

The original notebook remains available as historical provenance:

```text
data/Phase3-SHAP/raw_data_analysis.ipynb
```

Use `data/Phase3-SHAP/数据.xlsx` as the authoritative analytical workbook. The
English workbook is retained only as a historical translation and must not be
used for model fitting because several yield cells differ from the source.

### Figure 5 Redraw

Final exported Figure 5 assets and derived fit/plot-data files are included in:

```text
figures/figure5_uv_ms_redraw/
```

The raw UV-vis archive `UV.zip` is included in that folder. To regenerate the full Figure 5 redraw, run the generation scripts from `figures/figure5_uv_ms_redraw/`; alternatively, set the `UV_ZIP` environment variable to another raw archive path.

## Release Notes

- No manuscript or SI `.docx` files are included.
- No raw `.mhtml` AI exports are included; only cleaned HTML discussion archives are included.
- Third-party literature PDFs are not included.
- Large raw MS vendor folders and raw F-NMR spectra should be deposited separately if required for publication.

## Provenance

This curated release repo was created from the authors' local working archive.

See `DATA_AVAILABILITY.md` for included/excluded data decisions.
