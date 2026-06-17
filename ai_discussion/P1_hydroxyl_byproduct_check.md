# P1 Hydroxylation Byproduct Check

Question checked: whether the byproduct in which Br is replaced by OH is associated with oxygen or with added oxidants.

## Product Identity

The Br-to-OH byproduct is `P1`.

Supporting SI entries:

- `SI_V7.docx`, paragraph 48: `4-(Trifluoromethyl)phenol (P1)`.
- `SI_V7.docx`, paragraph 53: NMR spectra for P1.
- `SI_V7.docx`, paragraph 55: GC-MS chromatogram of crude reaction mixture yielding P1.

Thus `P1` corresponds to hydroxylation/ipso substitution of the aryl bromide to give 4-(trifluoromethyl)phenol.

## Dataset-Level Pattern

Final consolidated THIQ dataset: `Tetrahydroisoquinoline_ratio.xlsx` / `Phase2-2-BO/Tetrahydroisoquinoline_ratio.xlsx`.

Overall P1 statistics:

| Dataset | Rows | P1-positive rows | Mean P1 | Max P1 |
|---|---:|---:|---:|---:|
| Phase 1 initial | 334 | 29 | 0.0039 | 0.084 |
| Phase 2 after QD | 516 | 97 | 0.0130 | 0.202 |
| Final consolidated | 735 | 236 | 0.0256 | 0.292 |
| Phase 3 aligned product table | 960 | 286 | 0.0251 | 0.292 |

P1 is therefore a real, recurring byproduct, not a one-off impurity.

## Oxidant Check

The data do **not** support the idea that added oxidant causes P1.

In the final 735-row dataset:

| Oxidant variable | Meaning | Rows | P1-positive rows | P1 frequency | Mean P1 | Max P1 | Total P1 |
|---|---|---:|---:|---:|---:|---:|---:|
| `G0` | no added oxidant | 377 | 234 | 62.1% | 0.050 | 0.292 | 18.753 |
| `G1` | PhI(OAc)2 | 358 | 2 | 0.6% | ca. 0.000 | 0.029 | 0.039 |

In the Phase 3 aligned table:

| Oxidant variable | Meaning | Rows | P1-positive rows | Mean P1 | Max P1 |
|---|---|---:|---:|---:|---:|
| `G0` | no added oxidant | 525 | 281 | 0.045 | 0.292 |
| `G1` | PhI(OAc)2 | 428 | 5 | ca. 0.000 | 0.080 |
| `G2` | H2O2 | 2 | 0 | 0 | 0 |
| `G3` | PIFA | 1 | 0 | 0 | 0 |
| `G4` | Na2S2O8 | 1 | 0 | 0 | 0 |
| `G5` | iodosylbenzene | 1 | 0 | 0 | 0 |
| `G6` | I2 | 1 | 0 | 0 | 0 |

Interpretation: added oxidants, especially `PhI(OAc)2`, are not responsible for P1 formation in the available dataset. P1 is instead enriched under oxidant-free conditions.

## Oxygen / Atmosphere Check

The oxygen connection is plausible but not fully proven by the current data structure.

Reasons supporting an oxygen/air-associated hypothesis:

- The manuscript states that the initial model-reaction exploration was performed without degassing.
- P1 appears frequently in those nondegassed/oxidant-free datasets.
- Later `N2`-labeled rows in `Phase3-SHAP/data-en.xlsx` show much lower P1 under the optimized-like condition set.

For the optimized-like condition family (`A1/B1/C3/D1/E4/F3/G0/H3/I1/J5`):

| Subset | Rows | P1-positive rows | Mean P1 | Max P1 | Mean P0 | Mean P9 |
|---|---:|---:|---:|---:|---:|---:|
| Unlabeled/non-N2 rows | 37 | 29 | 0.108 | 0.292 | 0.140 | 0.255 |
| `N2`-labeled rows | 8 | 1 | 0.007 | 0.060 | 0.240 | 0.535 |

Representative comparison:

| Row | Atmosphere label | P0 | P1 | P9 | Note |
|---|---|---:|---:|---:|---|
| `721` | not labeled N2 | 0.288 | 0.108 | 0.052 | same optimized-like condition family |
| `849-N2-20250208 repeat` | N2 | 0.340 | 0.000 | 0.460 | same core condition family |
| `927-849-N2-20250208 repeat - 48 h` | N2, 48 h | 0.350 | 0.000 | 0.600 | same core condition family |

Important limitation: these are not a clean, fully paired atmosphere-control table, and the product sheet encodes the `N2` rows through numeric prefixes rather than preserving the full `N2` label. Therefore, the dataset supports **oxygen/air-associated** P1 formation as a hypothesis, but it does not yet prove oxygen is the oxygen atom source or the unique causal factor.

## Other Correlations

P1 is enriched under conditions that also look chemically productive or photochemically active:

- Photocatalyst: strongest with `C3` (2-isopropylthioxanthone), then `C2`.
- Additive: strongest with `E4` (LiCl).
- Base: strongest with `F3` (Na2CO3).
- Nickel source: stronger with `H3` (NiBr2.glyme) and `H1` (Ni(acac)2), weak with `H2` (NiBr2).
- Solvent: essentially absent in DMSO in the main 735-row dataset.

This suggests P1 is not simply an oxidant artifact. It likely arises from the active photochemical/Ni/amine manifold under air or adventitious oxygen/water.

## Mechanistic Takeaway

Best-supported wording:

> In addition to protodebromination (P9), the product map identified 4-(trifluoromethyl)phenol (P1), arising from formal replacement of bromide by hydroxyl. P1 was strongly enriched under oxidant-free, nondegassed conditions and was largely absent from PhI(OAc)2-containing conditions, suggesting that it is more consistent with an oxygen-/air-associated hydroxylation pathway than with direct oxidation by the added oxidant.

More cautious version:

> The formation of P1 appears oxygen- or air-associated rather than added-oxidant-induced, although a dedicated paired air/N2 control is required to establish the oxygen source and causal pathway.

Avoid saying:

> P1 is caused by the oxidant.

The checked data argue against that statement.

## Suggested Controls If This Becomes A Manuscript Claim

To make the P1 statement defensible, add a small paired table:

| Condition | Atmosphere | Added oxidant | Water/additive | P0 | P1 | P9 |
|---|---|---|---|---:|---:|---:|
| optimized-like condition | air/no degassing | none | standard |  |  |  |
| optimized-like condition | N2 | none | standard |  |  |  |
| optimized-like condition | O2 balloon or O2-saturated | none | standard |  |  |  |
| optimized-like condition | N2 | PhI(OAc)2 | standard |  |  |  |
| optimized-like condition | N2 | none | dry solvent/additives |  |  |  |
| optimized-like condition | N2 | none | added H2O |  |  |  |

This would distinguish oxygen quenching, O2-mediated hydroxylation, water-derived hydroxylation, and added-oxidant effects.
