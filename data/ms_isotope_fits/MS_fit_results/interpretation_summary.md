# MS fitting interpretation for 20260603 Ni/THIQ samples

## Short conclusion

The MS data support formation of Ni/THIQ/Br species close to the proposed neutral complex `NiBr2(THIQ)(THIQ-2H)`, formula `C18H20Br2N2Ni`.

The cleanest evidence is the positive-mode dibromide neutral adduct `[NiBr2(C18H20N2)+H]+`, calculated monoisotopic `m/z 480.94204`. In representative DMA data (`NiBr2+THIQ-5ul-495ulDMA-200-(+).d.csv`), the major theoretical peaks at `480.94204`, `482.93965`, and `484.93702` match observed peaks at `480.94160`, `482.93970`, and `484.93930`. The single-candidate cosine score is `0.9854`, and the H20/H22 mixture fit assigns `90.9%` of this dibromide-adduct family to the desired H20 target component.

The data also show strong one-bromide Ni isotope envelopes assigned to Br-loss/adduct forms of the same core. In the DMA samples, the `+41.0265 Da` adduct/isobaric cluster is very intense and fits as a mixture of the target H20 component and saturated H22 component. For `NiBr2+THIQ-5ul-495ulDMA-200-(+).d.csv`, the H-series mixture fit gives `45.6%` H20 target and `47.9%` H22 saturated component for this `+C2H3N` family, with cosine `0.9976`. Because this `+C2H3N` cluster appears strongly even in DMA-named samples, it should not be described mechanistically as a definite MeCN adduct unless the MS solvent/source conditions justify that assignment.

The direct Br-loss cation `[NiBr(THIQ)(THIQ-2H)]+` is less clean in DMA samples, but it is more plausible in the ACN samples. For `NiBr2+THIQ-5ul-ACN495ul-200-(+).d.csv`, the direct Br-loss target gives cosine `0.9655`, scale enrichment versus MeCN blank `61.3x`, and weighted mass error `0.00875 Da`.

## Practical interpretation

Use cautious wording:

> Positive-mode MS is consistent with Ni-B1/halide complexes containing two THIQ-derived ligands. Isotope-cluster fitting supports a dibromide Ni species close to `NiBr2(THIQ)(THIQ-2H)`, with the protonated dibromide adduct showing the cleanest match. Several Br-loss/adduct envelopes are best fit as mixtures of H20 and H22 ligand states, so the MS data support the proposed Ni/THIQ/Br manifold but do not prove a single isolated `NiBr2(THIQ)(THIQ-2H)` complex.

Avoid saying:

> The complex is definitively NiBr2(THIQ)(THIQ-2H).

That is too strong because the adduct/Br-loss envelopes include overlapping H-count components and possible source/adduct ambiguity.

## Main files

- `target_complex_fits.csv`: single-candidate fits for the proposed target forms.
- `h_series_mixture_fits.csv`: non-negative mixture fits across H18-H23 one-bromide families and H20/H22 dibromide-adduct families.
- `diagnostic_cluster_peaks.csv`: theoretical versus observed peak-level match table.
- `top5_fits_by_sample.csv`: top-ranked single-candidate fits per nonblank sample.
