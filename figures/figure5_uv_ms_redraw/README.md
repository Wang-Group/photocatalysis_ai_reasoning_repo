# Figure 5 UV-vis/MS Redraw

This folder contains the exported Figure 5 assets, raw UV-vis archive, derived UV-vis fitting outputs, MS isotope-fit plot data, and scripts used for the Figure 5 redraw.

The full raw UV-vis archive is included as `UV.zip`. To regenerate the complete figure from raw spectra, run:

```powershell
python generate_figure5_publication.py
```

Alternatively, set the `UV_ZIP` environment variable to another raw archive path before running.

The expected archive members include `UV/S93.xlsx`, `UV/S96.xlsx`, `UV/S99.xlsx`, and `UV/S100.xlsx`.
