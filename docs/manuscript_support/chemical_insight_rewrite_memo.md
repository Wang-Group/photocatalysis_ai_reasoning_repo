# Chemical insight rewrite memo

## One-sentence diagnosis

The current manuscript reads too much like an automation success story because the chemical claim is framed around degassing/O2 removal, but the final results are better explained as discovery of reaction regimes that control competing photocatalytic pathways, Ni activation, and substrate-dependent initiation.

## Recommended central thesis

The paper should not claim that "degassing solved the problem." A stronger and more defensible thesis is:

> AI-assisted closed-loop optimization converted a sparse photocatalytic C-N coupling landscape into chemical hypotheses about which reaction regimes are productive. The main chemical insight is that yield is governed by the alignment of three coupled factors: the excitation regime of the diaryl-ketone photocatalyst, suppression of direct aryl-halide reduction/debromination, and formation of a productive Ni/base/amine coordination environment. Degassing is useful as a mechanistic probe, but it is not the central solution.

This lets the paper keep the AI/automation contribution while giving the chemistry a real spine.

## Why the degassing story is weak

- The manuscript currently says oxygen sensitivity is the critical bottleneck and that reasoning-guided search alleviated O2-induced deactivation.
- The actual results are more mixed: degassing improves some cases, but it does not generally solve the chemistry.
- The final substrate results show substrate-dependent behavior: indoline works well even without degassing, aniline fails without degassing, and tert-butylamine remains only moderate.
- Therefore, degassing should be described as a diagnostic variable that reveals latent catalytic competence, not as the mechanistic endpoint.

## Stronger chemical insights already present in the data

1. Productive C-N coupling requires suppressing direct reduction/debromination.

The dataset shows that many conditions generate debrominated product P9 instead of desired P0. The best P0-forming conditions are not simply those with less oxygen; they cluster around conditions that redirect the photocatalytic manifold away from direct substrate reduction.

Useful language:

> The optimization did not simply maximize product formation; it mapped a competition between C-N coupling and aryl-halide reduction. This competition identified debromination as a mechanistic sink that had to be suppressed before high-yielding coupling could emerge.

2. Excitation wavelength is a true chemical lever, not just an optimization variable.

The 365 nm regime appears to access unproductive high-energy pathways. The shift to 440-450 nm is chemically meaningful because it changes which excited states or charge-transfer manifolds are accessible.

Safer language:

> The wavelength intervention suggests that the reaction outcome is controlled by the excited-state regime. Lower-energy irradiation suppresses unproductive direct reduction pathways associated with high-energy excitation and enables a more selective catalytic manifold.

Avoid overclaiming EDA unless directly supported:

> possible donor-acceptor interactions

is safer than:

> EDA complex formation dominates the mechanism

3. Additive/base identity encodes Ni activation chemistry.

DABCO and quinuclidine are not just "bases" in an optimization list. They likely define different coordination/reduction environments around Ni. This is a real chemical insight and should be emphasized.

Useful language:

> The substrate-dependent success of DABCO and quinuclidine indicates that base identity controls more than proton balance. These bicyclic amines can influence Ni speciation, ligand environment, and reductive initiation, which becomes decisive for difficult amine substrates.

4. Substrate class changes the initiation problem.

The indoline/aniline/tert-butylamine results should be used as chemistry, not just scope. They show that different amine classes need different initiation/supporting regimes.

Useful language:

> Substrate expansion revealed that the limiting step changes with amine class. Indoline, which can participate in alpha-C-H-associated initiation pathways, tolerated non-degassed conditions under a DABCO-based regime. Aniline, lacking this initiation handle, required a quinuclidine/Ni(acac)2 manifold and remained oxygen-sensitive. Sterically hindered tert-butylamine required focused tuning around the same coordination/reduction logic.

5. BO vs reasoning is chemically meaningful.

The BO failure for tert-butylamine is not just an AI benchmark. It shows that sparse statistical search can miss chemically structured manifolds when the important variables are categorical and mechanistic.

Useful language:

> Bayesian optimization sampled the numerical space efficiently but remained trapped near unproductive inorganic-base regimes. Reasoning-guided optimization instead transferred a mechanistic prior from the aniline problem: soluble bicyclic amines and Ni(acac)2 create a more favorable coordination/reduction environment for difficult amines.

## Data points to cite in the rewritten narrative

- Initial phase: P0 formation was rare; only 5 of 308 initial records showed nonzero P0, and the maximum P0 was about 2.3%.
- QD phase: P0-positive records increased to 60 of 182; maximum P0 reached about 17%.
- BO/later phase: P0-positive records increased to 159 of 245; 97 records were at or above 10% P0; maximum P0 in the archived non-wavelength table was about 28.8%.
- The highest P0 conditions are dominated by C3, E4, F3, G0, H1/H3, and J2/J5 patterns, consistent with the manuscript's move away from oxidant-containing conditions.
- Tert-butylamine benchmark: BO reached 9% maximum over 57 experiments, while reasoning-guided testing reached 51% maximum over 18 experiments.

## Rewrite strategy by manuscript section

### Abstract

Current problem:

The abstract makes oxygen sensitivity sound like the central bottleneck and claims the system "successfully alleviated O2-induced deactivation." This is too narrow and probably too positive.

Replacement direction:

Emphasize mechanistic regime switching: debromination suppression, excitation control, Ni/base/substrate matching.

Draft replacement abstract:

> Adaptive optimization has become central to automated chemical research, yet many closed-loop workflows remain confined to predefined parameter spaces and provide limited chemical interpretation when reaction landscapes are sparse or mechanistically discontinuous. Here, we report an AI-reasoning-in-the-loop optimization framework that integrates robotic synthesis, in-line NMR analysis, Bayesian optimization, and structured large-language-model reasoning to guide photocatalytic C-N coupling reactions. Applied to Ni-catalyzed amination with diaryl-ketone photocatalysts, the workflow revealed that productive coupling is limited not by a single parameter, but by competition among excited-state deactivation, direct aryl-halide reduction, and substrate-dependent Ni activation. Statistical exploration identified productive regions but plateaued under high-energy irradiation, while reasoning-guided analysis redirected the search toward an alternative excitation regime and substrate-specific Ni/base manifolds. These interventions improved model-reaction performance and enabled rapid adaptation to indoline, aniline, and sterically hindered tert-butylamine substrates. The results show that embedding chemical reasoning into closed-loop experimentation can convert optimization plateaus into mechanistic hypotheses, allowing autonomous platforms to redefine reaction regimes rather than merely tune variables.

### Introduction end paragraph

Current problem:

The introduction says the target is to maintain efficient diaryl-ketone coupling in the presence of oxygen. That locks the paper into a degassing/O2 story.

Replacement direction:

Make oxygen one observed constraint within a broader selectivity/regime problem.

Draft replacement paragraph:

> Based on this analysis, the reasoning module selected diaryl-ketone-mediated Ni-catalyzed C-N coupling as a challenging test case because these systems combine practical advantages with multiple mechanistic vulnerabilities: oxygen quenching of triplet states, direct substrate reduction under high-energy excitation, and substrate-dependent requirements for Ni activation. We therefore framed the optimization objective not as simple yield maximization, but as identification of reaction regimes that favor productive C-N bond formation over competing deactivation and reduction pathways.

### Section 2.3

Current problem:

The section moves from O2 sensitivity to BO to degassing, but the real chemical transition is from product/byproduct mapping to excitation-regime redesign.

Replacement direction:

Rename the section or subsection:

> Mapping Competing Photochemical Pathways and Redefining the Excitation Regime

Suggested bridge paragraph after the SHAP discussion:

> These results shifted the interpretation of the optimization plateau. Degassing improved yield in selected cases, indicating that oxygen quenching remained relevant, but oxygen removal alone did not explain the distribution of products across the dataset. In particular, high P9 formation and control experiments with diaryl ketone alone implicated direct photochemical aryl-halide reduction as a competing pathway. The optimization problem was therefore reformulated from "remove oxygen" to "identify an excitation and coordination regime that suppresses reduction while preserving productive Ni-catalyzed amination."

### Section 2.4

Current problem:

Substrate expansion reads like a list of cases. It should be framed as evidence that the mechanism changes with substrate class.

Replacement direction:

Use substrate classes as mechanistic probes.

Suggested opening:

> We next used substrate expansion to test whether the learned reaction regimes captured transferable chemical principles. The results showed that condition transfer was not universal; instead, different amine classes exposed different limiting steps in the catalytic cycle.

### Conclusion

Current problem:

The conclusion still says the intervention "suppressed oxygen quenching" as if O2 is the main story.

Replacement conclusion:

> We developed an AI-reasoning-in-the-loop framework that integrates robotic synthesis, in-line NMR analysis, Bayesian optimization, and structured language-model reasoning for adaptive photocatalytic reaction optimization. In Ni-catalyzed C-N coupling with diaryl-ketone photocatalysts, the platform revealed that productive coupling depends on coordinated control of excitation regime, competing aryl-halide reduction, and substrate-specific Ni/base activation chemistry. Statistical search efficiently located partially productive regions, but reasoning-guided analysis was required to reinterpret optimization plateaus and redefine the experimental manifold. The resulting excitation and Ni/base interventions enabled improved model-reaction performance and rapid adaptation to distinct amine classes. These findings show that autonomous optimization can generate chemical insight when reasoning modules are used not merely to propose additional experiments, but to reformulate the mechanistic hypotheses that define the search space.

## Claims to soften or remove

- Replace "oxygen sensitivity as the critical bottleneck" with "one mechanistic vulnerability among several".
- Replace "mitigation of O2-induced deactivation was selected as the optimization objective" with "oxygen sensitivity motivated the initial test case, but optimization revealed competing reduction and Ni-activation bottlenecks".
- Replace "successfully alleviated O2-induced deactivation" with "identified regimes in which productive coupling could compete more effectively with deactivation and reduction pathways".
- Avoid claiming EDA complex formation unless UV-vis or other evidence directly supports it.
- Avoid saying the system was autonomous if human-directed wavelength screening was essential. Say "reasoning-guided and human-authorized" or "reasoning-guided, human-directed wavelength screening".

## Suggested title options

1. AI-Reasoning-Guided Regime Redefinition in Photocatalytic C-N Coupling
2. Chemical-Reasoning-in-the-Loop Optimization of Photocatalytic C-N Coupling
3. From Optimization Plateaus to Mechanistic Regime Switching in Automated Photocatalysis
4. Reasoning-Guided Discovery of Productive Excitation and Ni-Activation Regimes for C-N Coupling

## Suggested figure/caption changes

- Figure 4 should not only show yield improvement. It should show the chemical transition: initial sparse P0 formation, emergence of P9/debromination as a mechanistic sink, SHAP-guided identification of variables, and wavelength/regime shift.
- Figure 5 should group substrate scope by mechanistic class: aliphatic/alpha-C-H-enabled amines, aniline-like substrates, sterically hindered amines.
- Figure 6 should be framed as "statistical search vs mechanistic transfer", not only BO vs LLM.

## Short response to boss's comment

The boss is right that the current manuscript reads like a bundle of automation steps. The fix is not to add more AI wording; it is to make the chemistry explicit. The revised story should say that the platform learned why the reaction was hard: high-energy excitation promoted debromination, oxidant-containing conditions suppressed productive coupling, and difficult amines required different Ni/base initiation environments. Degassing was an early hypothesis and a useful diagnostic, but the final chemical insight is reaction-regime control.

