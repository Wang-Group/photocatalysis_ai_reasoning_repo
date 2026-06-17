# Manuscript Caveats Requiring Additional Support

This checklist summarizes claims that are not fully supported by the current SI/text/data files checked in this repository. These points should either be supported with explicit raw data, SI tables/figures, or primary citations, or softened in the manuscript.

## Highest-Priority Caveats

1. **Diaryl-ketone-only debromination control**
   - Current manuscript claim: control experiments confirmed that the diaryl ketone photocatalyst alone, even without Ni catalyst or LiCl, can reduce the aryl bromide.
   - Current support found: manuscript/memo statements and one internal note suggesting C3 can generate C9/P9.
   - Missing support: explicit SI/raw control entry showing conditions such as aryl bromide + C3, no Ni, no LiCl, light, and quantified P9/C9 formation.
   - Recommended action: add a control table/figure to the SI, or soften to **control observations suggested** rather than **control experiments confirmed**.

2. **UV-vis 420 nm Ni-amine assignment**
   - Current manuscript claim: mixing Ni salt with tetrahydroisoquinoline gives a new absorption feature around 420 nm, indicating a Ni-amine complex or charge-transfer species.
   - Current support found: manuscript text and general AI discussion of Ni-amine complexes.
   - Missing support: raw UV-vis spectra or SI figure with controls for Ni salt alone, amine alone, Ni + amine, and ideally Ni + amine + relevant additives.
   - Recommended action: cite the exact UV-vis SI figure/data, and use **consistent with** rather than **indicating** unless the assignment is independently established.

3. **SHAP result linking photocatalyst identity to P9**
   - Current manuscript claim: SHAP analysis showed strong correlation between photocatalyst identity and P9 formation.
   - Current support found: SHAP/decision-tree notebook exists; repo data independently show strong association between photocatalyst family and P9. A quick independent model ranked photocatalyst family `C` as the largest aggregate feature group for P9.
   - Missing support: final SHAP plot/output or table that readers can inspect directly.
   - Recommended action: include the SHAP plot/table in the SI and cite it directly. If only using the current notebook, describe as **model analysis associated photocatalyst identity with P9 formation**.

4. **Exact 440-450 nm yield assignments under N2 and nondegassed conditions**
   - Current manuscript claim: 440-450 nm gave 95% under N2 degassing and 53% without degassing.
   - Current support found: `Tetrahydroisoquinoline_ratio.xlsx` contains `OY` values around 0.95 and 0.53.
   - Missing support: spreadsheet rows do not clearly label atmosphere/degassing in the checked columns.
   - Recommended action: make sure Figure 4C or an SI table explicitly maps each yield to atmosphere, wavelength, and optimized condition.

5. **Indoline exact 93% / 94% yields**
   - Current manuscript claim: optimized condition 3 gave 93% under N2 and 94% without degassing for indoline.
   - Current support found: GPT archive supports the reasoning for DABCO/Ni-based rescue of indoline; manuscript text contains the exact values.
   - Missing support: explicit raw/SI table rows for the 93% and 94% project yields were not found in the checked spreadsheets/text layer.
   - Recommended action: add/cite an SI optimization table or figure containing the exact indoline entries.

6. **Aniline nondegassed failure or poor-performance contrast**
   - Current manuscript claim: optimized condition 2 gave 97% under N2 but negligible/poor product without degassing.
   - Current support found: GPT archive states the 97% aniline result with quinuclidine/Ni(acac)2; manuscript text contains the oxygen contrast.
   - Missing support: explicit nondegassed aniline comparison data in a spreadsheet/SI text table.
   - Recommended action: cite/add the paired degassed vs nondegassed aniline entries.

7. **Tert-butylamine 32% without degassing**
   - Current manuscript claim: reasoning-guided optimization reached 51% under N2 and 32% without degassing.
   - Current support found: BO comparison is strongly supported: 57 BO experiments max 9%; 18 reasoning-guided experiments max 51%.
   - Missing support: the 32% without-degassing tert-butylamine result was not found in the checked BO CSV files.
   - Recommended action: add/cite the exact nondegassed tert-butylamine entry.

## Literature / Framing Caveats

8. **Cost range for diaryl ketones vs Ir/Ru photosensitizers**
   - Current manuscript claim: diaryl ketones are low-cost alternatives, with specific cost ranges compared with Ir/Ru systems.
   - Current support found: AI archives discuss low cost and practical attractiveness.
   - Missing support: primary vendor-price snapshot or literature source for exact numerical cost ranges.
   - Recommended action: either cite vendor prices/date and purity/package size, or remove exact price numbers and state qualitatively.

9. **General oxygen sensitivity of diaryl-ketone/EnT systems**
   - Current manuscript claim: diaryl ketone systems often require rigorous degassing because of oxygen sensitivity.
   - Current support found: AI archives and manuscript logic discuss oxygen quenching.
   - Missing support: primary citations showing this is broadly true across the cited diaryl-ketone systems.
   - Recommended action: qualify as **many reported systems** or **under the reported conditions**, and cite specific examples.

10. **Exact literature debromination percentages**
    - Current manuscript/archive discussion includes numerical ranges such as high debromination in ET systems and lower debromination in EnT systems.
    - Current support found: Doubao archive states these ranges; project data support P9 as a real side pathway.
    - Missing support: direct checking against the original literature/SI entries.
    - Recommended action: do not quote exact percentages unless verified from the cited papers. Otherwise use qualitative wording: **more frequent**, **substantially reduced**, **not eliminated**.

## Data-Wording Caveat Already Identified

11. **DMSO promoting debromination**
    - Current manuscript claim: DMSO consistently promoted debromination.
    - Current support found: in the consolidated dataset, DMSO rows show no productive P0 and frequent P9 formation.
    - Important nuance: DMSO did not show a higher mean P9 than DMA in the checked consolidated file.
    - Recommended wording: **DMSO-containing conditions gave no productive P0 in the consolidated dataset and frequently produced the debrominated P9 product, motivating the move to DMA.**

## Short Action List for SI/Manuscript Cleanup

- Add a compact control table for photocatalyst-only/no-Ni/no-LiCl debromination, or soften the claim.
- Add/cite the UV-vis spectra and use cautious assignment language.
- Export/include the SHAP feature-importance plot/table for P9.
- Add/cite exact paired atmosphere data for 440-450 nm, indoline, aniline, and tert-butylamine.
- Verify all cost, oxygen-sensitivity, and literature debromination percentage claims against primary sources.
- Revise DMSO wording to match the dataset nuance.
