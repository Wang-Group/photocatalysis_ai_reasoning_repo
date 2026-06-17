# Broad Ni species mining

This folder contains a broad isotope-envelope search for additional Ni-containing species in the 20260603 positive-mode MS CSV exports.

Candidate space: mononuclear and binuclear Ni species with 0-2 Br for mononuclear, 1-4 Br for binuclear, 0-4 THIQ-derived C9HxN ligand units, and H/Na/MeCN/DMA/glyme adduct variants.

Filtering criteria used for `filtered_candidate_ni_species.csv`: cosine >= 0.86, NRMSE <= 0.55, at least 3-4 major isotope peaks matched, weighted mass error <= 0.035 Da, scale >= 500, and sample/blank scale enrichment >= 8 where a blank match exists.

Use `top_distinct_ni_species_by_sample.csv` for practical inspection. Use `consensus_ni_species_across_samples.csv` to identify species recurring across samples.

Caution: adduct identity can be ambiguous for near-isobaric solvent/source species. Treat high-quality formula fits as support for a Ni/Br/THIQ composition family, not proof of a specific gas-phase adduct unless supported by acquisition conditions.
