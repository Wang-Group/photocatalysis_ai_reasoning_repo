# Revised Manuscript Strategy: Debromination-Centered Scientific Framing

This note proposes a new manuscript logic based on the latest `manuscript_v15.docx`, the internal revision comments, repo-data validation, and a first-pass literature check.

## Core Reframing

The manuscript should move away from the current framing:

> AI selected diaryl ketone photocatalysts because they are low-cost but oxygen-sensitive, so the study optimizes oxygen tolerance.

A stronger and more chemically meaningful framing is:

> Ni/photocatalytic C-N coupling with aryl halides is limited by competition between productive C-N bond formation and unproductive aryl-halide reduction/debromination. This side-product problem is broadly relevant to metallaphotoredox aryl-halide chemistry, but is often under-analyzed in product-scope-focused C-N coupling papers. The automated platform can quantify not only the desired product but also multiple side products, allowing the system to identify debromination as a mechanistic bottleneck and solve it by changing the excitation regime.

This makes the paper about a real chemical problem, not just about AI or coordination-environment language.

## Why This Is Better

1. **It connects to a field-level problem.**
   - Aryl-halide reduction/protodehalogenation is a known competing pathway in photoredox/metallaphotoredox chemistry.
   - Literature examples show debrominated or hydrodehalogenated aryl-halide products as side products in Ni/photoredox-type couplings.

2. **It explains why wavelength mattered.**
   - The successful intervention was not simply more light or better oxygen removal.
   - The key was moving away from a high-energy excitation regime that promoted aryl-halide reduction/debromination.

3. **It highlights what is unique about the automated platform.**
   - Most methodology papers optimize and report the desired product.
   - This work systematically tracks product distributions: desired C-N product P0 plus debromination P9, solvent-derived arylation P7, halogen exchange P8, cyanation P11, etc.
   - That side-product-aware dataset allows the platform to diagnose why yield is low.

4. **It reduces overdependence on vague AI reasoning.**
   - Avoid making the key story ?AI reasoned about coordination environment.?
   - The more informative story is ?AI/literature reasoning plus product-distribution data identified a competing aryl-halide reduction manifold and suggested excitation-regime redesign.?

## Recommended Structural Changes

### 1. Move Most of ?AI-Identified Exploration Target? Into the Introduction

Current section 2.2 reads too much like the AI chose a target because diaryl ketones are cheap but oxygen-sensitive. Move the field/background content earlier into the Introduction and rewrite it around unresolved selectivity problems.

Suggested Introduction flow:

1. Automated optimization is powerful but often treats yield as a black-box objective.
2. Photocatalytic Ni-catalyzed C-N coupling is attractive but mechanistically fragile because reaction outcomes depend on photocatalyst, Ni state, base/additive, substrate, solvent, oxygen, and wavelength.
3. Organic photocatalysts/diaryl ketones are attractive lower-cost alternatives to noble-metal photocatalysts, but they introduce different photophysical constraints.
4. A key under-addressed problem is side-product control. In aryl-halide metallaphotoredox chemistry, unproductive aryl-halide reduction/protodehalogenation can compete with cross-coupling, yet product-scope reports often do not systematically map this pathway.
5. Therefore, this study uses automation and NMR to quantify both target product and side products, allowing reasoning-guided optimization to ask: **how can the excitation regime be redirected to suppress aryl-halide reduction while preserving Ni-catalyzed C-N bond formation?**

### 2. Rename Section 2.2

Replace:

> 2.2 AI-Identified Exploration Target

With something like:

> 2.2 Side-Product-Aware Exploration of Organic-Photocatalyst Ni C-N Coupling

or:

> 2.2 Mapping Competing Aryl-Halide Reduction in Ni/Photocatalytic C-N Coupling

This makes the section scientific rather than AI-centered.

### 3. Rewrite the Exploration Target Paragraph

Current target:

> mitigate oxygen sensitivity in diaryl ketone-mediated systems

New target:

> distinguish whether low yield arises from oxygen quenching, unproductive aryl-halide reduction/debromination, or insufficient productive Ni-catalyzed C-N bond formation, and identify conditions that shift selectivity toward P0.

Suggested replacement paragraph:

> Based on this literature analysis, we selected diaryl-ketone-mediated Ni-catalyzed C-N coupling as a demanding test case not only because organic photocatalysts offer a practical alternative to precious-metal complexes, but also because this reaction class exposes a broader selectivity problem in aryl-halide photocatalysis. Productive amination must compete with direct or Ni-associated aryl-halide reduction, leading to protodehalogenated arene byproducts, as well as solvent-derived and additive-derived side reactions. We therefore framed the optimization objective as side-product-aware reaction-regime discovery: identifying conditions that suppress aryl-halide reduction/debromination while maintaining productive Ni-catalyzed C-N bond formation.

### 4. Put ET vs EnT in a Cautious Mechanistic Box

The ET vs EnT distinction is promising, but should not be presented as an absolute literature law unless every cited paper is checked.

Safe language:

> Mechanistically, ET-dominant photoredox manifolds can generate strongly reducing photocatalyst or nickel species that may promote aryl-halide reduction, whereas EnT/direct-excitation manifolds avoid net electron injection into the substrate but remain sensitive to triplet quenching and may still produce reduced arene byproducts under unsuitable excitation conditions. Thus, ET/EnT classification provides a useful hypothesis for side-product risk, but product selectivity ultimately depends on the specific photocatalyst, wavelength, Ni complex, base, and hydrogen-atom/proton donors.

Avoid:

> ET always gives severe debromination; EnT eliminates debromination.

Better:

> EnT/direct-excitation strategies may reduce some over-reduction pathways, but do not automatically solve debromination.

### 5. Reposition Oxygen Sensitivity

Oxygen should be a factor, not the central problem.

Suggested logic:

- Degassing improved yields in selected cases.
- But oxygen removal alone did not solve the optimization plateau.
- Product distribution showed substantial P9/debromination.
- Therefore, oxygen sensitivity was one dimension of the problem, while excitation-driven aryl-halide reduction was the more actionable bottleneck for the model system.

Suggested sentence:

> Although oxygen quenching remained relevant, the product-distribution data showed that low yield could not be reduced to oxygen sensitivity alone; debromination to P9 was a major competing pathway, requiring redesign of the excitation regime rather than simply more rigorous degassing.

## How to Present Our Contribution

The most convincing contribution is not ?AI optimized yield.? It is:

1. Literature-informed AI selected a chemically challenging organic-photocatalyst/Ni C-N coupling space.
2. Automated NMR did not only measure desired product; it mapped side products across hundreds of reactions.
3. The dataset revealed that low yield was a selectivity problem: P0 vs P9/P7/P8/P11.
4. Reasoning-guided analysis converted that observation into a hypothesis: high-energy irradiation promotes unproductive aryl-halide reduction/debromination.
5. Wavelength screening validated the hypothesis: 440-450 nm shifted the reaction toward productive C-N coupling.
6. Substrate expansion then tested whether this regime was transferable or whether substrate-specific Ni/base activation was needed.

## Literature Points to Verify and Cite

Use these as literature anchors, but verify exact details before final citation formatting.

1. **MacMillan/Buchwald 2016 Science C-N coupling**
   - Supports classic Ir/Ni photoredox C-N amination and Ni(I)/Ni(III)-type logic.
   - Useful for background, not necessarily for debromination quantification.

2. **Zhu et al. 2023 Org. Chem. Front. TXO amination**
   - Supports thioxanthen-9-one as inexpensive organic photocatalyst and an EnT-type mechanism involving triplet TXO and aryl-Ni(II)-amino intermediates.
   - Useful for diaryl ketone/EnT discussion.

3. **Kinetics/mechanistic Ni/Ir photoredox ArBr/RBr study**
   - Explicitly reports aryl bromide-derived side products including solvent coupling and protodebromination.
   - Useful evidence that aryl-halide-derived reduction side products are not unique to our system.

4. **Ni/Ir photoredox silylation of aryl bromides**
   - Reports debrominated adduct as an identified side product and shows side-product distribution changes with base/ligand/catalyst.
   - Useful as a concrete example that debromination appears across Ni/photoredox aryl-halide cross-couplings beyond C-N coupling.

5. **Nickel photocatalytic aryl halide and amine C-N bond coupling, Tetrahedron 2026**
   - Highlights that excitation wavelength can prevent side reactions while accessing the catalytic cycle.
   - Very useful conceptual support for our wavelength-switch argument, although it is a newer paper and should be positioned carefully depending on submission timing/citation policy.

## What Needs More Support Before Final Manuscript

1. Do not say diaryl-ketone-only/no-Ni/no-LiCl control is ?confirmed? unless the SI contains the control table.
2. Add or cite raw UV-vis spectra if discussing the 420 nm Ni-amine feature.
3. Add the SHAP/P9 feature-importance plot or soften the SHAP claim.
4. Tie exact 95/53, 93/94, 97/nondegassed, and 51/32 yields to explicit SI tables or figure captions.
5. Verify exact literature debromination percentages before using numbers.
6. Keep DMSO wording nuanced: DMSO gave no productive P0 and frequent P9 in the consolidated dataset, but did not show higher mean P9 than DMA.

## Proposed New Manuscript Spine

**Introduction**

- Self-driving labs need mechanistic reinterpretation, not only numerical optimization.
- Ni/photocatalytic C-N coupling is a challenging case because product formation competes with oxygen quenching, aryl-halide reduction/debromination, solvent/additive side reactions, and substrate-specific Ni activation.
- Organic photocatalysts/diaryl ketones are attractive but under-explored from a side-product-control perspective.
- Gap: literature often reports optimized product scope, but not systematic side-product maps across large condition spaces.
- This work uses automation + NMR + reasoning to map and redirect reaction regimes.

**Results 2.2/2.3**

- Broad exploration maps P0 and side products.
- P9/debromination emerges as a major competing pathway.
- DMSO, oxidant, photocatalyst, and wavelength trends point to reduction/debromination rather than oxygen alone.

**Results 2.4**

- Wavelength redesign: lower-energy excitation suppresses debromination and gives optimized condition 1.
- UV-vis can be supportive, but only with cautious language and data.

**Results 2.5**

- Substrate expansion is not just scope: each amine class tests whether the optimized excitation regime is transferable.
- Indoline/aniline/tert-butylamine reveal additional substrate-dependent base/Ni requirements.

**Discussion/Conclusion**

- The platform?s main value is side-product-aware mechanistic optimization.
- It solves a field-relevant selectivity problem, not just a self-created optimization issue.
- AI reasoning is useful when anchored to experimental product distributions and literature-verified mechanistic hypotheses.
