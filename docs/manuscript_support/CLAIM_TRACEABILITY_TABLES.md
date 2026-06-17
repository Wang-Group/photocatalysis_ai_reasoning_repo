# Claim Traceability Tables

Purpose: repo-level traceability for manuscript claims. This file is not intended to be inserted into the manuscript or SI. It records where each major claim is supported, what type of evidence supports it, and what caveats should be remembered during text revision.

Status terms:

- Supported: directly supported by a repo dataset, SI figure/table, or generated audit file.
- Supported with caveat: support exists, but the wording must remain limited or the source is a figure/SI table rather than a raw machine-readable workbook.
- Interpretive: data support the observation, but mechanistic wording should use "consistent with", "suggests", or "supports" rather than "proves".
- Needs source link: the value is visible in the SI/manuscript figure, but the exact raw/source data file has not been linked in the repo.

## Quantitative And Experimental Claims

| Claim | Repo/SI support | Status | Notes |
| --- | --- | --- | --- |
| Phase 1 contains 334 initial/random/class-representative trials. | `Phase1-Initial/Tetrahydroisoquinoline.xlsx`; `Figures/Figure4_regeneration/output/figure4_claim_checks.csv` (`phase1_row_count = 334`). | Supported | Canonical dataset policy confirms this is the current Phase 1 table. |
| Productive P0 formation was rare in Phase 1. | `Figures/Figure4_regeneration/data/phase1_initial_final_analysis_334.xlsx`; `Figures/Figure4_regeneration/output/figure4_claim_checks.csv` (`phase1_P0_positive_count = 5`). | Supported | Phase 1 max P0 is 2.3%, so use "ca. 2%" or "low single-digit" rather than strict "<=2%" if precision matters. |
| QD/GA added 182 experiments, increasing cumulative rows to 516. | `Phase2-1-QD/Tetrahydroisoquinoline.xlsx`; `Figures/Figure4_regeneration/output/figure4_claim_checks.csv` (`qd_row_count = 516`, `qd_added_rows = 182`). | Supported | The repo README gives the same cumulative lineage. |
| QD/GA increased P0-forming conditions from 5 to 73 and max P0 to 17.0%. | `Figures/Figure4_regeneration/output/figure4_claim_checks.csv` (`phase1_P0_positive_count = 5`, `qd_P0_positive_count = 73`, `qd_P0_max_percent = 17.0`). | Supported | Good quantitative claim. |
| BO/final THIQ dataset contains 735 reactions. | `Phase2-2-BO/Tetrahydroisoquinoline_ratio.xlsx`; root `Tetrahydroisoquinoline_ratio.xlsx`; `Figures/Figure4_regeneration/output/figure4_claim_checks.csv` (`bo_row_count = 735`, `overall_equals_bo = True`). | Supported | Root final workbook duplicates the Phase2-2-BO workbook by normalized content hash. |
| BO improved P0 to about 29%. | `Figures/Figure4_regeneration/output/figure4_claim_checks.csv` (`bo_P0_max_percent = 28.76`). | Supported | Manuscript can round to 29%. |
| P9 is a widespread byproduct in the final 735-reaction dataset. | `Figures/Figure4_regeneration/data/phase2_bo_final_analysis_735.xlsx`; computed P9-positive count = 596/735. | Supported | Strong support for product-resolved/byproduct-aware framing. |
| P1 is a recurring but condition-dependent byproduct in the final 735-reaction dataset. | `Figures/Figure4_regeneration/data/phase2_bo_final_analysis_735.xlsx`; computed P1-positive count = 236/735. | Supported | The interpretation should avoid calling P1 a universal pathway. |
| P1 is enriched under oxidant-free conditions and nearly absent with PhI(OAc)2. | `Figures/Figure4_regeneration/data/phase2_bo_final_analysis_735.xlsx`: G0 rows = 377, P1-positive = 234; G1 rows = 358, P1-positive = 2. | Supported with caveat | This assumes the manuscript coding G0 = oxidant-free and G1 = PhI(OAc)2. Keep a reagent-code legend accessible. |
| DMSO-containing conditions gave no productive P0 and frequent P9. | `Figures/Figure4_regeneration/data/phase2_bo_final_analysis_735.xlsx`: D2 rows = 48, P0-positive = 0, P9-positive = 46. | Supported with caveat | This assumes D2 = DMSO. Do not overstate DMSO as having higher average P9 than all DMA cases. |
| Expanded THIQ/365 nm control gives 33% without degassing and 62% with degassing. | `SI_V10.docx`, Figure S87 entries 7 and 6. | Supported | Entry 7 = 365 nm LED, air, P0 33%; entry 6 = 365 nm LED, N2, P0 62%. |
| Optimized condition 1 reaches 95% P0 at 440-450 nm under N2. | `SI_V10.docx`, Figure S87 entry 2; `Figures/Figure4_regeneration/output/figure4_claim_checks.csv` (`wavelength_P0_max_percent = 95.0`). | Supported | Good. Figure S87 entry 1 also shows 98% without Na2CO3/bpy-UiO-67. |
| Optimized condition 1 gives 53% P0 without degassing. | `SI_V10.docx`, Figure S87 entry 5. | Supported with caveat | We trust Figure S87 entry 5. The exact P0=53/P1=14/P9=22 raw source workbook was not found in the Figure 4 regeneration data, so this remains SI-figure-supported rather than raw-workbook-linked. |
| Under nondegassed optimized condition 1, major remaining byproducts include P1 and P9. | `SI_V10.docx`, Figure S87 entry 5: P1 = 14%, P9 = 22%. | Supported | Useful for discussing oxygen/air-associated residual side reactions after wavelength optimization. |
| Removing Na2CO3 and bpy-UiO-67 still gives high yield under the 440-450 nm regime. | `SI_V10.docx`, Figure S87 entry 1: P0 = 98%. | Supported | Supports the point that these additives are not essential under the optimized lower-energy regime. |
| Indoline condition gives 93% under N2 and 94% under air. | `SI_V10.docx`, Figure S89 entries 1 and 8. | Supported | Entry 1 = standard condition, P0 93%; entry 8 = air atmosphere, P0 94%. |
| Aniline optimized condition gives 97% under N2 and negligible product under air. | `SI_V10.docx`, Figure S88 entries 1 and 4. | Supported | Entry 1 = P0 97%; entry 4 = air atmosphere, P0 0%, SM1 98%. |
| Tert-butylamine reasoning-guided condition gives 51% under N2 and 32% under air. | `SI_V10.docx`, Figure S90 entries 1 and 2. | Supported | Entry 1 = P0 51%; entry 2 = air atmosphere, P0 32%. |
| Tert-butylamine BO comparison: 57 BO experiments, max 9%; 18 reasoning-guided experiments, max 51%. | `Figures/Figure6_regeneration/output/figure6_claim_checks.csv`; `Figures/Figure6_regeneration/output/figure6_regeneration_check.md`. | Supported | Strong quantitative comparison. |

## Mechanistic And Spectroscopic Claims

| Claim | Repo/SI support | Status | Notes |
| --- | --- | --- | --- |
| NiBr2-glyme plus THIQ/B1 forms a visible Ni-amine absorption feature. | `SI_V10.docx`, Figure S92; `UV-Visible titration experiments and equilibrium constants/README.md`; `UV-Visible titration experiments and equilibrium constants/uvvis_ni_li_thiq_report.md`. | Supported | Data support Ni/B1 coordination and visible absorption. Avoid assigning one exact isolated structure from UV-vis alone. |
| LiCl shifts the Ni/B1 absorption toward the 440-450 nm irradiation window. | `SI_V10.docx`, Figure S93; `UV-Visible titration experiments and equilibrium constants/uvvis_ni_li_thiq_report.md`. | Supported | Good support for wavelength-regime argument. |
| Global UV-vis fitting supports stepwise binding up to three THIQ/B1 ligands. | `UV-Visible titration experiments and equilibrium constants/uvvis_ni_li_thiq_report.md`; `UV-Visible titration experiments and equilibrium constants/uvvis_ni_li_thiq_model_comparison.csv`; `UV-Visible titration experiments and equilibrium constants/uvvis_ni_li_thiq_species_distribution_1to3.csv`; `UV-Visible titration experiments and equilibrium constants/uvvis_ni_li_thiq_species_spectra_1to3.csv`. | Supported with caveat | Use "stoichiometric components" or "Ni-THIQ species"; do not claim exact halide/DMA constitution. |
| At high THIQ loading, fitted bis- and tris-THIQ Ni species dominate and absorb at 444 nm. | UV-vis report: at 36 equiv THIQ, HG2 = 71.03%, HG3 = 25.58%; epsilon at 444 nm = 187 and 321 M-1 cm-1. | Supported | Good quantitative support for excitation of a Ni-amine/halide manifold. |
| Free ITX is not the main absorber under 440-450 nm irradiation. | `SI_V10.docx`, Figure S100; main Figure 5A. | Supported with caveat | Safer wording: "440-450 nm avoids the main absorption band of free ITX" rather than "ITX is not excited at all." |
| ITX perturbs the Ni/B1/LiCl absorption manifold. | `SI_V10.docx`, Figures S95-S96; main Figure 5C. | Supported | Observation is supported. Mechanistic role remains interpretive. |
| Irradiating the Ni/B1/LiCl/ITX mixture gives a yellow-to-red color change and broad visible absorption. | `SI_V10.docx`, Figure S99; Figure S104; main Figure 5D. | Supported | Supports formation of a new photochemical Ni-containing state or mixture. |
| ITX acts as a ligand-like carbonyl additive that stabilizes reduced Ni species. | Figure S95-S99/S104 plus literature analogy and MS/EPR context. | Interpretive | Keep cautious: "consistent with", "we propose", or "may assist stabilization"; do not state as definitively proven. |
| Positive-mode MS supports Ni/B1/halide complexes containing two THIQ-derived ligands. | `20260603/MS_fit_results/interpretation_summary.md`; `20260603/MS_fit_results/target_complex_fits.csv`; `20260603/MS_fit_results/h_series_mixture_fits.csv`. | Supported with caveat | MS supports a Ni/THIQ/Br manifold, not one isolated complex. |
| MS proves a single NiBr2(THIQ)(THIQ-2H) complex. | Same MS files. | Not supported as written | The MS interpretation file explicitly warns against definitive single-complex wording. |
| EPR supports reduced Ni species under irradiation. | `SI_V10.docx`, Figures S105-S106. | Weak/interpretive | Use only as auxiliary evidence unless the SI provides stronger spectral assignment. |
| P1 is associated with air/oxygen/adventitious water rather than added PhI(OAc)2. | Final 735-row statistics plus Figure S87 entry 5. | Supported with caveat | Data support condition association; they do not identify the exact oxygen/hydrogen source mechanistically. |
| Wavelength switching suppresses aryl-halide degradation/P9 relative to high-energy irradiation. | Figure S87 entries 5-9; `Figures/Figure4_regeneration/output/figure4_claim_checks.csv` (`wavelength_P9_max_percent <= 32.1` in staged wavelength data). | Supported | This is a strong point for the scientific story. |

## AI-Guidance Claims

| Claim | AI/source support | Experimental follow-up | Status | Notes |
| --- | --- | --- | --- | --- |
| Human-AI literature reasoning helped motivate diaryl-ketone/Ni C-N coupling as the test case. | `AI dicussion/Doubao_photocatalysis_debromination_discussion.html`; `AI dicussion/GPT_discussion.html`; `AI dicussion/README.md`. | Model THIQ workflow and Figure 4. | Supported with caveat | Phrase as "human-AI literature reasoning motivated" rather than "the model autonomously selected." |
| AI/reasoning discussion identified debromination/P9 as an important reaction issue to examine. | Doubao debromination discussion HTML and related AI discussion reports. | P9 appears in 596/735 final THIQ rows; Figure 4/S87 wavelength controls. | Supported with caveat | AI conversation is hypothesis/provenance, not primary literature proof. Literature statements still need primary citations. |
| Reasoning-guided analysis motivated wavelength screening as a discrete intervention. | `AI dicussion/GPT_discussion.html` contains wavelength/light-source discussion and suggested wavelength changes; the human-AI discussion specifically treats light source as a variable. | Figure S91 wavelength screen; Figure S87 optimized-condition controls; Figure 4C. | Supported with caveat | Best wording: "human/chemical reasoning, assisted by AI, motivated wavelength screening." |
| AI discussion proposed soluble organic bases such as DABCO for indoline/aniline. | `AI dicussion/GPT_discussion.html` includes DABCO recommendations and literature comparisons. | Figure S89 optimized indoline condition uses DABCO and gives 93%/94%. | Supported | Keep human-in-loop nuance because the human corrected and refined the AI proposals. |
| AI discussion highlighted quinuclidine/Ni(acac)2 as useful for aniline-like substrates. | `AI dicussion/GPT_discussion.html` includes quinuclidine/Ni(acac)2 recommendations and optimized-condition discussion. | Figure S88 optimized aniline condition gives 97% under N2. | Supported | Strong AI-provenance row. |
| AI discussion helped frame tert-butylamine as a difficult, sterically hindered substrate needing different Ni/base/additive conditions. | `AI dicussion/GPT_discussion.html` contains tert-butylamine difficulty discussion and diaryl-ketone-compatible tuning suggestions. | Figure S90 and Figure 6 regeneration checks: 18 reasoning-guided tests, max 51%; air comparison 32%. | Supported with caveat | Some AI literature interpretations were corrected by the human; describe this as iterative human-AI reasoning. |
| The LLM alone discovered final optimized conditions. | AI archives plus experimental files. | Final conditions were reached through AI suggestions, human correction, and experimental refinement. | Not supported as written | Avoid autonomous-discovery wording. |

## Repo Traceability Gaps To Keep In Mind

| Gap | Practical impact | Suggested repo-only fix |
| --- | --- | --- |
| Exact raw/source workbook for Figure S87 entry 5 (P0 53%, P1 14%, P9 22%) was not located in the Figure 4 regeneration data. | Manuscript can cite Figure S87 entry 5, but repo provenance is SI-figure-based rather than raw-workbook-based. | Add the original source table for Figure S87 or a CSV copy of entries 1-9. |
| Reagent-code mapping for columns such as D2, G0, and G1 is not centralized in this traceability file. | Dataset-derived claims require readers to know D2 = DMSO and G0/G1 oxidant coding. | Add a small reaction codebook or link the existing design-space legend if already present. |
| SHAP feature-attribution results are visible in Figure 4C but not exported as a standalone table in the traceability layer. | Numerical/model claims are harder to audit outside the figure. | Export SHAP model target, split, test metrics, and top features to CSV/MD. |
| Some support is currently SI-figure-based rather than raw-data-based, especially S87-S90 control tables. | Acceptable for manuscript drafting, but weaker for repo reproducibility. | Add source CSV/XLSX files for S87-S90 table entries. |
| AI discussion files support hypothesis generation, not factual literature proof. | AI-related claims must not be treated as citations. | Pair AI-provenance rows with primary literature references during final text revision. |
