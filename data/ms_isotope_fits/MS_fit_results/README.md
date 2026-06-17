# Ni/THIQ MS isotope-cluster fit

Raw CSV exports were treated as centroided positive-mode peak lists. The fit searches the strongest observed peak within +/-0.08 Da of each theoretical isotope-envelope peak, then scores the observed vector against the theoretical relative isotope envelope by cosine similarity and normalized RMSE.

The most chemically relevant target is NiBr2(THIQ)(THIQ-2H), formula C18H20Br2N2Ni as the neutral complex. In positive ESI, the diagnostic ions tested here are the Br-loss cation [NiBr(THIQ)(THIQ-2H)]+, its MeCN/DMA/glyme adducts, and proton/sodium adducts of the neutral dibromide complex.

Files written:
- all_candidate_fits.csv
- target_complex_fits.csv
- top5_fits_by_sample.csv
- diagnostic_cluster_peaks.csv
- h_series_mixture_fits.csv
- selected SVG isotope overlays
