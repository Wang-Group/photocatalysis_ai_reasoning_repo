# Detailed Manuscript Proofread: AI Provenance and Data Support

Scope: `manuscript_v15.docx`, cleaned AI discussion archives, source AI DOCX/MHTML files, embedded manuscript/SI figures, and machine-readable repo datasets. This audit focuses on two questions:

1. Do the AI conversations actually support the manuscript's AI-related claims?
2. Do the experimental datasets support the numerical values and experimental claims in the manuscript?

## Executive Summary

The manuscript's broad story is supportable, but several statements should be tightened.

- **Strongly supported:** phase-1/QD/BO row counts, P0 plateau around 28.8%, P9/debromination as a major side product, SHAP-style association of photocatalyst identity with P9, aniline 97% under optimized condition 2, tert-butylamine BO 57 experiments/9% vs reasoning-guided 18 experiments/51%.
- **Partially supported:** AI-guided condition design for indoline/aniline/tert-butylamine. The AI conversations did guide hypotheses, but the manuscript should avoid implying the LLM autonomously discovered final optimized conditions without human experimental feedback.
- **Needs correction or added support:** 95% and 53% as P0 yields, 33%/62% from amine-loading expansion, indoline 94% without degassing, aniline nondegassed failure, tert-butylamine 32% without degassing, and diaryl-ketone-only/no-Ni/no-LiCl debromination control.
- **Major data-format issue:** several high values appear in figure images or `Overall Yield`/`OY` fields, while the machine-readable target-product column `P0`/`P0C-N` does not match those values. The manuscript must define whether each value is target C-N product yield, total product/overall yield, NMR conversion, isolated yield, or figure-only scope yield.

## A. AI Conversation Support for AI-Related Claims

| Manuscript location | Claim | AI archive support | Verdict | Revision advice |
|---|---|---|---|---|
| P13, P20-P23 | The platform integrates LLM-based reasoning and activates it after statistical convergence to propose strategic changes. | The AI archives show human-AI discussions and condition proposals, but they do not prove the software automatically activated the LLM based on a formal convergence criterion. | **Partially supported by archive; workflow claim needs platform/log support.** | If this is true from the platform implementation, cite workflow/log/procedure. Otherwise write ?the reasoning module was invoked when optimization plateaued.? |
| P15, P25-P29 | The reasoning module selected diaryl-ketone-mediated Ni C-N coupling as the exploration target because of cost, oxygen sensitivity, direct substrate reduction, and substrate-dependent Ni activation. | Doubao archive supports analysis of organic/heterogeneous photocatalysts, diaryl ketone/TXO EnT systems, oxygen sensitivity, and debromination. It does not clearly show an autonomous ?selection? step or verified cost numbers. | **Partially supported.** | Recast as ?literature analysis and AI discussion motivated selection? rather than ?the reasoning module selected.? Move field/problem content to Introduction. |
| P26 | LLM identified diaryl ketones as low-cost ($0.10-$5/mmol), structurally diverse, established in Ni catalysis, but oxygen-sensitive. | AI archive discusses low-cost/organic PCs and TXO/diaryl ketone systems, but exact price range and broad oxygen claim need primary/vendor support. | **Partially supported; exact numbers not AI/data-validated.** | Either cite vendor snapshot/primary sources or remove exact prices. Qualify oxygen sensitivity. |
| P27-P28 | ET vs EnT framing; diaryl ketones predominantly EnT; EnT systems more oxygen-sensitive. | Doubao supports ET/EnT framing and diaryl ketone/TXO as EnT-dominant. The comparative ?EnT more oxygen-sensitive? claim is mechanistically plausible but not directly proven in the archive. | **Supported for framing; weak for comparative strength.** | Use cautious language: ?can be particularly sensitive? or ?may be more vulnerable under triplet EnT conditions.? |
| P40-P41, P46 | SHAP and controls identified debromination/P9 and photocatalyst identity as major factors. | Manuscript Figure 4C visibly shows SHAP analysis of P9 with photocatalyst features `C_C3`, `C_C2`, `C_C4`. The notebook exists, but final numerical SHAP output is not separately exported. Control experiment claim is not found. | **SHAP/P9 supported by figure; control claim not supported.** | Keep SHAP claim if Figure 4C remains. Remove ?control experiments confirmed diaryl ketone alone...? unless a control table is added. |
| P43-P46, P67 | Reasoning module identified wavelength as a key variable and guided wavelength screening. | GPT archive contains wavelength suggestions for indoline/aniline and optimized condition 1 at 440-450 nm. Manuscript Figure 4C shows the final optimized condition uses 440-450 nm. However, the AI archive does not clearly show a prior AI recommendation for the model THIQ wavelength-screening sequence itself. | **Partially supported.** | Safer: ?reasoning-guided analysis motivated wavelength screening? rather than ?the model identified wavelength? unless the exact AI turn is cited. |
| P48-P54 | LLM-guided substrate expansion: LLM proposed Ni(acac)2/quinuclidine for aniline and DABCO/NiBr2 for indoline. | GPT archive strongly supports this. It contains literature tables, recommended DABCO/low-Ni/no-LiCl logic, and later Opt-2/Opt-3 interpretation. | **Supported, with human-in-loop nuance.** | State ?AI-human reasoning discussion proposed/prioritized? rather than implying the final recipes came entirely from the LLM. |
| Figure 5 caption | ?The language model proposed to lower Ni loading and use an organic base for better solubility.? | GPT archive supports lowering Ni loading, replacing Na2CO3 with DABCO/organic base, omitting LiCl, and using quinuclidine/Ni(acac)2 for aniline. | **Supported.** | Good, but ?better solubility? is only part of the rationale; also mention sacrificial reductant/ligand-like base if space permits. |
| P51 | Indoline blue color and poor conversion suggested altered Ni coordination; reasoning module proposed DABCO/Ni adjustment. | GPT archive supports the blue-color observation, DABCO, NiBr2, and indoline-specific reasoning. | **Supported as AI-guided hypothesis.** | Do not overstate as proven mechanism; ?suggested? and ?consistent with? are appropriate. |
| P52 | Quinuclidine highlighted as base/ligand/sacrificial reductant for aniline; Ni(acac)2 selected. | GPT archive strongly supports quinuclidine/Ni(acac)2; Figure 5 supports 97% product. | **Supported.** | Good. Keep if exact data table remains. |
| P56-P59, Figure 6 | LLM/knowledge-guided tert-butylamine optimization used literature and prior optimized conditions; 18 conditions achieved 51%. | GPT archive supports tert-butylamine difficulty and quinuclidine/soluble-base reasoning. `reasoning_results_18.csv` supports 18 experiments and 51% max. | **Strongly supported for 51%; 32% unsupported.** | Keep 57/9 vs 18/51. Add support for 32% without degassing or remove it. |
| P63-P70 | Reasoning-guided optimization converts plateaus into chemical hypotheses. | Overall archive supports this at narrative level, especially substrate-specific reasoning and tert-butylamine comparison. | **Supported, but should be framed as human-AI reasoning.** | Use ?reasoning-guided? or ?human-AI reasoning? rather than purely autonomous AI discovery. |

## B. Experimental Dataset Support for Claimed Values

### B1. Model Reaction / THIQ Dataset

| Claim | Dataset support | Verdict | Notes / fix |
|---|---|---|---|
| Initial design: 264 initial experiments + 70 additional trials = 334. | `Phase1-Initial/README.md` and `Tetrahydroisoquinoline(MAP_Elites_1).xlsx` support 334 rows and 5 P0-positive rows. SI text also states 264 + 70. | **Supported.** | Good. |
| Effective class space = 1,920 combinations. | SI text states this. Not independently recomputed in this audit. | **Supported by SI text, not independently derived.** | Acceptable if class-count derivation is clear in SI. |
| Search space >2 x 10^4 recipes. | Manuscript/figure state this; not recomputed here. | **Needs derivation or SI calculation.** | Add a short SI calculation from category counts and ratio levels. |
| Initial P0 trace <=2%; P0-forming rows from 5. | Phase1 workbook: P0-positive rows = 5; max P0 = 0.023. Figure 4A shows P0 formation 1.5%. | **Supported.** | ?<=2%? is slightly rounded; max is 2.3% in phase-1 table. Use ?ca. 2%? or ?mostly <=2%.? |
| Side products P9/P7/P8/P11 are common. | Final 735-row table: P9 nonzero 596/735, P7 445/735, P8 134/735, P11 25/735. | **Strongly supported.** | Good. This is one of the strongest data-backed claims. |
| DMSO-containing conditions gave no productive P0 and frequent P9. | Final table: DMSO (`D2`) rows = 48; P0 nonzero = 0; P9 nonzero = 46. | **Supported with nuance.** | Do not say DMSO has higher mean P9 than DMA; it does not in the checked table. |
| QD/GA: 182 additional experiments; P0-forming conditions increased 5 to 73; yield improved 2% to 17%. | `Phase2-1-QD/README.md`: 516 rows = 334 + 182; P0-positive rows = 73. Workbook max P0 = 0.17. | **Supported.** | ?Seven iterations? should be backed by QD provenance/log if possible. |
| BO: P0 improved to 28.8%. | Final table: max P0 = 0.287557 (NO 721), with another 0.286751 (NO 694). | **Supported.** | Good. |
| Brief N2 degassing improved 28.8% to 34%. | In checked machine-readable THIQ tables, no P0 around 0.34 in the main consolidated table. Phase3 product sheet has P0 = 0.34 for NO 849, but it is not clearly linked to ?brief N2 degassing? from the table alone. | **Partially supported / annotation missing.** | Add/cite exact degassing-control row with atmosphere and condition. |
| Expanding amine loading to 9 equiv increased yield to 33% without degassing and 62% with degassing. | Values 0.33 and 0.62 appear in `OY`/Overall Yield entries, but checked P0 values near those rows are blank/low in the consolidated table. Phase3 product sheet contains P0 up to 0.39/0.35/0.34, but not P0 = 0.62. | **Not supported as P0 yield by checked dataset.** | Clarify whether these are total NMR conversion/overall yield or target P0. Add explicit P0 table if true. |
| SHAP: B_ratio strongly influences P0; photocatalyst identity influences P9. | Manuscript Figure 4C visibly supports: P0 SHAP has `B_ratio`; P9 SHAP has `C_C3`, `C_C2`, `C_C4`. Notebook exists. | **Supported by figure; raw output should be archived.** | Export SHAP feature table/plot to SI. |
| Diaryl-ketone-only/no-Ni/no-LiCl control induced aryl-bromide reduction. | Not found in SI text, raw spreadsheets, or figure tables. Only manuscript/memo/internal note. | **Not supported.** | Remove ?confirmed,? add SI control table, or soften to ?suggested.? |
| 440-450 nm gave 95% P0 under N2 and 53% P0 without degassing. | Manuscript Figure 4C displays product 1 as `95% (85%)a` under optimized condition 1, where footnote `a` is the CFL-light condition rather than the nondegassed condition. Checked raw THIQ tables do **not** contain P0 = 0.95 or P0 = 0.53. `OY` near 0.95/0.53 appears, but with P0 blank/low and substantial P9/P7/P8. | **Figure supports the 95% figure value and separately shows an 85% CFL condition; the checked raw dataset still does not support 95%/53% as P0 values.** | Critical: add raw wavelength/scope table with atmosphere labels, including the 53% nondegassed experiment if it is retained. |
| UV-vis 420 nm Ni-amine feature. | No raw UV-vis data found in checked repo. Manuscript text only. | **Not supported by dataset.** | Add spectra/data and use ?consistent with.? |

### B2. Substrate Expansion / Figure 5

| Claim | Dataset / figure support | Verdict | Notes / fix |
|---|---|---|---|
| Optimized condition 1 transfers to primary/secondary aliphatic amines in moderate to excellent yields. | Manuscript Figure 4C shows product scope: product 1 95%, 2 99%, 3 81%, 4 78%, 5 89%, 6 98%, 7 56%, 8 77%. | **Supported by embedded figure.** | Raw table should be added if not already in SI. |
| Indoline gives trace/poor product under optimized condition 1. | GPT conversation states 1% for indoline under condition 1. Figure 5/SI support poor starting entries. | **Supported by AI archive; raw source should be cited.** | Good if raw table added/cited. |
| Optimized condition 3 gives 93% indoline under N2. | Manuscript Figure 5C visibly shows product 20, 93%. GPT archive earlier defines Opt-3 as 88% (NO17), later figure/manuscript use 93%. | **Supported by manuscript figure, but AI archive has older 88% value.** | Update AI-provenance wording: LLM helped reach Opt-3; final 93% appears to be later human/experimental refinement. |
| Optimized condition 3 gives 94% indoline without degassing. | Not found in checked raw data, SI text, or visible figure. | **Not supported.** | Add paired air/nondegassed data or remove. |
| Aniline optimized condition 2 gives 97% under N2. | GPT archive explicitly states NO47 97%. Manuscript Figure 5B visibly shows product 9, 97%. | **Supported.** | Good. |
| Same aniline condition gives negligible product without degassing. | Figure 5B has an entry with 440-450 nm, 40 C showing 0 product and recovered aryl bromide 104, but it is not clearly labeled ?without degassing? in the visible figure. No raw nondegassed table found. | **Partially supported / condition label missing.** | Add/cite the exact nondegassed comparison row. |
| Figure 5 caption: LLM proposed Ni(acac)2/quinuclidine and DABCO/NiBr2 strategies. | GPT archive supports these proposals and the subsequent human experimental update. | **Supported with human-in-loop nuance.** | Avoid wording ?optimized condition by LLM? if final values came after human fine-tuning. |

### B3. Tert-Butylamine / Figure 6

| Claim | Dataset support | Verdict | Notes / fix |
|---|---|---|---|
| Starting from optimized condition 2, initial tert-butylamine yield was 21% under N2. | `reasoning_results_18.csv` first row has yield 0.21; Figure 6/embedded table also shows Opt-2 21. | **Supported.** | Good. |
| BO search space included substrate/photocatalyst/additive/base/nickel and loadings. | `BO-tert-butylamine/README.md` and notebook support C/E/F/H plus loading variables; manuscript says five-variable space including amine loading, photocatalyst identity/loading, additive type/loading, inorganic base identity/loading, nickel salt identity/loading. | **Mostly supported; wording should match actual 9-dimensional encoded inputs.** | Say ?four categorical variables and five loading variables? if aligning to notebook. |
| BO: nine iterations, 57 experiments, best 9%. | README: 20 initial + sampling_0 to sampling_8 = 37 = 57. `results.csv`: 57 rows, max 0.09. Figure 6 shows 9%. | **Strongly supported.** | Good. |
| Reasoning-guided: 18 conditions, best 51%. | `reasoning_results_18.csv`: 18 rows, max 0.51. Figure 6 shows 51%. | **Strongly supported.** | Good. |
| Reasoning-guided 51% under N2 and 32% without degassing. | 51% supported. 32% not found in `reasoning_results_18.csv`, `results.csv`, or visible Figure 6. | **51 supported; 32 unsupported.** | Add paired nondegassed row or remove 32%. |
| Reasoning-guided variables were quinuclidine/organic base, Ni source, photocatalyst. | GPT archive and Figure 6 support quinuclidine as chemical-knowledge variable; the best reasoning condition uses E2/quinuclidine and H1/Ni(acac)2. | **Supported.** | Good. |

## C. Highest-Priority Corrections

1. **Resolve P0 vs OY/Overall Yield.**
   - In the main THIQ spreadsheet, `P0` is the target C-N product. `OY`/Overall Yield often tracks total product/byproduct signal and can be high even when P0 is blank or low.
   - The manuscript currently uses ?yield? in ways that appear to mix P0 yield, overall NMR yield, conversion, and figure/scope yield.

2. **Add raw support for 95%, 85%, and 53%.**
   - Figure 4C visibly shows product 1 as `95% (85%)a`.
   - Footnote `a` refers to irradiation under 32 W CFL for 24 h with cooling fans, not to a nondegassed condition.
   - Manuscript text says 95% under N2 and 53% without degassing.
   - Checked raw tables do not show P0 = 95% or P0 = 53%.
   - Add raw wavelength/scope table with atmosphere and light-source labels, or change the text to match the available data.

3. **Remove or support diaryl-ketone-only control.**
   - Current ?control experiments confirmed...? is not supported in SI/data checked.
   - Add a no-Ni/no-LiCl/C3-only control table if true.

4. **Add exact paired atmosphere tables.**
   - Missing/unclear for: 34% N2 after BO plateau, 33/62 amine-loading expansion, 53% nondegassed optimized condition 1, indoline 94% without degassing, aniline nondegassed failure, tert-butylamine 32% without degassing.

5. **Correct AI-autonomy language.**
   - The archive supports human-AI reasoning, not fully autonomous LLM discovery of final conditions.
   - Preferred wording: ?the reasoning module/human-AI discussion proposed/prioritized...? and ?experiments then validated/refined...?

## D. Suggested Manuscript-Wording Edits

- Replace: **?Control experiments confirmed that the diaryl ketone photocatalyst alone...?**
  - With: **?Product-distribution analysis suggested that photocatalyst identity was associated with aryl-halide reduction; targeted control experiments are needed/are shown in Table Sx to establish whether the diaryl ketone alone can drive debromination.?**

- Replace: **?yield increased to 33% without degassing and 62% with degassing?** unless raw P0 values are provided.
  - With: **?overall product conversion increased..., while target P0 formation remained limited...?** if those are OY values.

- Replace: **?The model identified excitation wavelength...?**
  - With: **?Reasoning-guided analysis motivated wavelength screening as a testable intervention...?**

- Replace: **?optimized condition 2/3 by the language model?**
  - With: **?optimized condition 2/3 developed through human-AI reasoning and experimental refinement.?**

- Replace broad AI target framing:
  - From: **oxygen sensitivity mitigation**
  - To: **side-product-aware suppression of aryl-halide reduction/debromination while preserving C-N coupling.**

## E. Bottom Line

The manuscript can be made much stronger by shifting from an ?AI optimized oxygen sensitivity? story to a ?side-product-aware, reasoning-guided reaction-regime redesign? story. The data strongly support the existence of a sparse landscape and dominant P9/debromination competition. The AI archive supports meaningful human-AI guidance for substrate-specific optimization, especially aniline and tert-butylamine. The remaining work is evidentiary cleanup: make sure every exact yield is backed by a raw table with product identity, wavelength, atmosphere, and whether the number is P0 yield, total conversion, or isolated yield.
