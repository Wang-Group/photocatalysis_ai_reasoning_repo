# AI Discussion Archive

This folder contains cleaned, browser-readable archives of AI discussions used as background material for the photocatalysis/Ni-catalyzed C-N coupling manuscript.

## Files

| File | Purpose |
|---|---|
| `GPT_discussion.html` | Cleaned HTML version of the GPT discussion originally exported from `source/GPT discussion.docx`. Human and ChatGPT turns are separated, and non-empty Word tables are preserved. |
| `Doubao_photocatalysis_debromination_discussion.html` | Cleaned HTML version of the Doubao photocatalysis discussion, the inserted debromination follow-up, and the later Doubao debromination evidence discussion. Human and AI turns are separated, and all source tables are preserved. |
| `manuscript_html_cross_validation_report.md` | HTML-only cross-validation report comparing manuscript claims with the cleaned GPT/Doubao archives. |
| `manuscript_html_repo_cross_validation_report.md` | Expanded cross-validation report that also checks supporting repo data, spreadsheets, notebooks, and internal memos. |
| `manuscript_caveats_requiring_additional_support.md` | Focused checklist of manuscript claims that need added SI/raw-data/primary-literature support or softer wording. |
| `manuscript_revision_strategy_debromination_framing.md` | Proposed revision strategy that reframes the manuscript around side-product-aware debromination control and wavelength redesign. |
| `detailed_manuscript_ai_and_data_proofread.md` | Detailed claim-by-claim proofread of whether the AI discussions support the AI-related manuscript narrative and whether the experimental datasets support the stated values. |
| `P1_hydroxyl_byproduct_check.md` | Focused check of the Br-to-OH byproduct P1, including whether the data support oxygen/air association or added-oxidant causation. |
| `manuscript_revision_guidance_P9_P1.md` | Paragraph-level guidance for revising `manuscript_v15.docx` around the P9/P1 byproduct-centered story. |
| `source/` | Original source files used to generate/validate the HTML archives. Keep this folder as the provenance record. |

## Source Files

The `source/` folder currently contains:

| Source file | Used for |
|---|---|
| `GPT discussion.docx` | Original GPT discussion document. |
| `0-photocatalysis_doubao.mhtml` | Original Doubao discussion on photoredox nickel-catalyzed C-N coupling substrate/condition trends. |
| `nickel_photocatalysis_debromination_doubao.mhtml` | Original Doubao discussion focused on debromination/protodebromination evidence and ET vs EnT comparison. |

## Cleaning and Formatting Applied

The generated HTML files were cleaned for readability and provenance control:

- Removed Doubao page chrome, footer text, generated-content banners, and date/disclaimer headers.
- Translated remaining Chinese UI/source labels into English.
- Removed standalone placeholder `Table` labels while preserving the actual tables.
- Preserved all real tables from the source documents.
- Grouped conversation content into `Human` and `AI`/`ChatGPT` turn boxes.
- Kept the GPT and Doubao discussions in separate HTML files to avoid mixing provenance.

## Validation Status

Validation was performed against the files in `source/`.

For `Doubao_photocatalysis_debromination_discussion.html`:

- Source tables: 50
- HTML tables: 50
- Table fingerprint/order check: passed
- Human turns: 15
- AI turns: 14
- No remaining Chinese-character lines
- No Doubao footer/banner artifacts
- No common parsing corruption markers such as `????????`, `undefined`, `[object Object]`, or replacement characters

For `GPT_discussion.html`:

- Non-empty Word tables preserved: 17
- Human/ChatGPT discussion turns separated
- No remaining Chinese-character lines
- No Doubao artifacts

Note: Exact text is not byte-identical to the MHTML exports because UI artifacts were intentionally removed and one mixed Chinese/English phrase was translated for consistency. The scientific discussion content and tables were retained.

## Usage Notes

Use these HTML files as an organized discussion archive and background reference while drafting or revising the manuscript. Because the content is AI-generated, do not cite claims directly from these HTML files in the manuscript. Instead, use them to identify hypotheses, trends, and candidate references, then verify each claim against the primary literature or supporting information.

Recommended workflow:

1. Use `Doubao_photocatalysis_debromination_discussion.html` to review broad photocatalysis trends, substrate/condition comparisons, and debromination discussion.
2. Use `GPT_discussion.html` to review the optimization discussion around indoline, aniline, 4-tert-butylaniline, tert-butylamine, 2-methylpiperidine, and 2-pyrrolidone.
3. Check any manuscript-ready mechanistic statements against the original papers before copying into the manuscript.
4. Keep the `source/` folder unchanged so future edits can be traced back to the original exported conversations.
