# UV-vis Controls For ITX/LiCl/B1 Irradiation

This folder contains raw and exported UV-vis control data collected on 2026-06-22 for evaluating whether the red, air-sensitive species observed under the optimized 440-450 nm manifold can originate from free ITX or from mixtures lacking nickel.

## Contents

- `THIQ-ITX-LiCl.csv`: exported UV-vis spectra from the Cary/Varian software. The spectra span approximately 200-800 nm.
- `THIQ-ITX-LiCl.BSW`: Cary/Varian batch/software raw file associated with the exported spectra.
- `THIQ+ITX+LiCl-N2.DSW`: Cary/Varian raw data file for the nitrogen-handled THIQ/ITX/LiCl series.
- `THIQ+ITX+LiCl-N2-440-450nm-1h-expose to air.DSW`: Cary/Varian raw data file for the air-exposed sample after 440-450 nm irradiation.
- `现象/`: photographs of the THIQ/ITX/LiCl control samples before irradiation, after irradiation, and after exposure to air.

## SI Mapping

These data support the UV-vis control figures in the Supporting Information:

- Figure S101: THIQ/ITX/LiCl control without nickel, comparing 365 nm and 440-450 nm irradiation and subsequent exposure to air.
- Figure S102: ITX-only control after 440-450 nm irradiation and subsequent exposure to air.
- Figure S103: ITX-only control after 365 nm irradiation and subsequent exposure to air.

Figure S109 is a separate reaction-mixture visual control and is not sourced from this 20260622 folder.

## Raw Label Note

The raw export and Cary/Varian software files contain one sample label:

```text
THIQ+ITX+LiCl-N2-355nm-1h
```

This is a sample-label typo. The experiment was performed under 365 nm irradiation, consistent with the SI Figure S101 legend and caption. The raw files are preserved without modification for provenance.
