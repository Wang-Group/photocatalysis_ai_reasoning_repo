# Figure 5 UV-vis/MS Redraw

This folder contains the exported Figure 5 assets, derived UV-vis fitting outputs, MS isotope-fit plot data, and scripts used for the Figure 5 redraw.

The full raw UV-vis archive is not included in this Git repository. To regenerate the complete figure from raw spectra, place `UV.zip` in this folder or set the `UV_ZIP` environment variable to the raw archive path before running:

```powershell
python generate_figure5_publication.py
```

The expected archive members include `UV/S93.xlsx`, `UV/S96.xlsx`, `UV/S99.xlsx`, and `UV/S100.xlsx`.
