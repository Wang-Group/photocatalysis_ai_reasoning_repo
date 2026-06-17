# Other Ni species from broad isotope-envelope mining

## Summary

The broad search supports several additional Ni/Br/THIQ composition families beyond the originally proposed `NiBr2(THIQ)(THIQ-2H)` assignment. The most defensible assignments are mononuclear Ni/Br species that contain one to three THIQ-derived ligands and show both Ni/Br isotope envelopes and strong sample-over-blank enrichment.

The strongest additional species in the representative DMA sample (`NiBr2+THIQ-5ul-495ulDMA-200-(+).d.csv`) are:

| Assignment family | Formula fitted | m/z | Cosine | Weighted mass error |
|---|---:|---:|---:|---:|
| Two-ligand dibromide + DMA/H adduct, close to the target complex | `C22H30Br2N3NiO` | 568.01049 | 0.9847 | 0.00388 Da |
| One-ligand dibromide + DMA/H adduct | `C13H21Br2N2NiO` | 436.93695 | 0.9990 | 0.00061 Da |
| One-ligand monobromide + DMA adduct | `C13H18BrN2NiO` | 354.99512 | 0.9587 | 0.00501 Da |
| Two-ligand monobromide/adduct envelope | `C20H25BrN3Ni` | 444.05809 | 0.9680 | 0.01518 Da |
| Possible tris-ligand dibromide/H adduct | `C27H32Br2N3Ni` | 614.03124 | 0.9843 | 0.00468 Da |
| Possible tris-ligand monobromide/H adduct | `C27H31BrN3Ni` | 534.10507 | 0.9933 | 0.01821 Da |

The user-specified neutral tris-ligand species `NiBr2(C9H11N)(C9H10N)2` corresponds to `C27H31Br2N3Ni`. This is the same composition family as the fitted protonated ion `[M+H]+ = C27H32Br2N3Ni` at `m/z 614.03124`. In the representative DMA sample, this ion gives cosine `0.9843`, sample/blank enrichment `5687x`, and weighted mass error `0.00468 Da`. The corresponding sodium adduct `[M+Na]+ = C27H31Br2N3NiNa` at `m/z 636.01318` is much weaker and has poor isotope-envelope shape in the same sample (cosine `0.5318`), so the evidence favors the protonated/adducted tris-ligand dibromide signal rather than a strong sodium adduct.

## Interpretation

The MS data are not showing only one Ni species. They support a Ni/Br/THIQ manifold containing:

- a two-ligand dibromide species close to `NiBr2(THIQ)(THIQ-2H)`;
- one-ligand NiBr2/THIQ species;
- monobromide Br-loss/source-fragment/adduct species;
- possible higher-ligated tris-THIQ Ni species.

The two-ligand dibromide assignments are most relevant to the manuscript mechanism because they connect directly to the UV-vis-supported Ni-B1/halide manifold. The one-ligand and monobromide species are useful supporting evidence that the MS ionization/source conditions generate a family of related Ni/Br/THIQ ions rather than a single isolated molecular ion.

## Caution

Do not overstate the broad-mining output as structure proof. Formula fits are based on centroided MS1 isotope envelopes only. Adduct identity can be ambiguous, especially for `+MeCN`, `+DMA`, `+glyme`, `+H`, and `+Na` alternatives that can create near-isobaric clusters. Br-free Ni-ligand hits and binuclear high-mass hits appear in the broad tables, but I would treat them as low-confidence unless supported by MS/MS, exact acquisition solvent/adduct information, or additional targeted spectra.

Recommended manuscript-style wording:

> Positive-mode MS revealed a family of Ni/Br/THIQ-containing ions rather than a single isolated molecular ion. In addition to the protonated dibromide species close to `NiBr2(THIQ)(THIQ-2H)`, isotope-envelope fitting supports related one-ligand, two-ligand, monobromide, and possible tris-ligand Ni/THIQ/Br species. These data support formation of a Ni-B1/halide coordination manifold, while the exact solution composition is likely a mixture of related complexes.
