# F-NMR Data Analysis

This folder contains the raw F-NMR spectra and the processing code used to regenerate `result.xlsx`.

## Folder Contents

- `dataset/before/`: pre-reaction spectra.
- `dataset/after/`: post-reaction spectra.
- `NMR_process/`: local helper functions for interpolation, shift correction, peak detection, and integration.
- `run_f_nmr_analysis.py`: standalone processing script.
- `F_NMR_Data_analysis.ipynb`: notebook wrapper around the standalone script.
- `result.xlsx`: regenerated output workbook.

Only directories ending in `-F` are processed. Samples are paired by the numeric prefix in the folder name, for example sample `20` pairs the corresponding before and after `-F` folders.

## Reproduce The Workbook

From this folder:

```powershell
python -m pip install -r requirements.txt
python run_f_nmr_analysis.py
```

The command rewrites:

```text
result.xlsx
```

The script uses paths relative to this folder, so it does not depend on any original machine-specific local path.

## Output Sheets

`result.xlsx` contains:

- `summary`: one row per sample, with `Sample_ID`, source folder names, peak positions, integrals, and overall yield.
- `legacy_pairs`: the previous alternating peak/integral layout, now with `Sample_ID`, source folders, and `Row_Type`.
- `product_peaks`: long-format product peak table for easier manual checking.

## Processing Notes

The numerical workflow follows the original notebook:

1. Read `spectrum_processed.csv` for paired before/after spectra.
2. Align the before spectrum to the after spectrum using cross-correlation in the reference region from -170 to -150 ppm.
3. Normalize each spectrum by the internal reference integral.
4. Detect newly formed product peaks in the -70 to -50 ppm region.
5. Integrate product peaks and report their summed normalized integral as `Overall_Yield`.

Peak integration follows the original code behavior: it averages the positive signal over the peak window and multiplies by the window width.
