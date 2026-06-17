# Ni/LiCl/THIQ UV-vis Titration Analysis

This folder contains the UV-vis titration data and fitting workflow used to support the manuscript discussion of the 440-450 nm Ni-B1/halide absorption manifold.

## Contents

- `Ni+LiCl+THIQ.xlsx`: UV-vis titration workbook.
- `analyze_ni_li_thiq_uvvis.py`: standalone fitting and reporting script.
- `requirements.txt`: Python packages needed to run the script in a clean environment.
- `uvvis_ni_li_thiq_report.md`: generated analysis report.
- `uvvis_ni_li_thiq_model_comparison.csv`: model-comparison table.
- `uvvis_ni_li_thiq_reference_model_check.csv`: non-cooperative/reference-model check.
- `uvvis_ni_li_thiq_species_distribution_1to3.csv`: fitted species distribution.
- `uvvis_ni_li_thiq_species_spectra_1to3.csv`: fitted component spectra and molar absorptivities.
- `uvvis_ni_li_thiq_speciation_and_spectra.png`: generated summary figure.
- `ja9b11049_si_001.pdf` and `kudisch-et-al-2019-energy-transfer-to-ni-amine.pdf`: reference literature files used to compare fitting strategy and interpretation.

## Reproduce

From this folder:

```powershell
python -m pip install -r requirements.txt
python analyze_ni_li_thiq_uvvis.py
```

The script uses paths relative to this folder and writes the generated report, CSV tables, and PNG figure back into this folder.

## Interpretation Notes

The primary model fits the full spectra using a stepwise binding scheme:

```text
H + G <=> HG
HG + G <=> HG2
HG2 + G <=> HG3
```

Here `H` is the initial Ni/LiCl-containing species and `G` is free THIQ/B1. The fitted labels `HG`, `HG2`, and `HG3` are stoichiometric components, not definitive structural assignments of exact halide or solvent coordination.

The main values used in the manuscript/SI discussion are:

- `K1 = 2.88e3 M^-1`
- `K2 = 24.84 M^-1`
- `K3 = 0.4265 M^-1`
- `beta13 = 3.05e4 M^-3`
- At 36 equiv THIQ/B1: `HG = 3.39%`, `HG2 = 71.03%`, `HG3 = 25.58%`
- At 444 nm: `epsilon(HG2) = 187 M^-1 cm^-1`, `epsilon(HG3) = 321 M^-1 cm^-1`

These results support a mixture of bis- and tris-THIQ Ni species absorbing in the 440-450 nm region. UV-vis fitting alone should not be used as structural proof of a single isolated `[Ni(II)(THIQ)3Cl2]` complex.
