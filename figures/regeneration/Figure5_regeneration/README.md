# Figure 5 Regeneration

This folder contains scripts and assets used to regenerate Figure 5A schematic drafts and update the Figure 5 caption text in the manuscript.

## Inputs

- `assets/human_chemist_icon.png`
- `assets/llm_robot_chemist_icon.png`
- `assets/reasoning_diagnosis_icon.png`
- `assets/gpt_image2_icon_sprite.png`

## Run

```powershell
python .\make_figure5A_reasoning_decision_map.py
python .\make_figure5A_gpt_component_assembled.py
python .\make_figure5A_coherent_with_BC.py
```

The generated drafts are written to `output/` as SVG, PNG, and PDF files.

## Main Outputs

- `output/figure5A_reasoning_decision_map_draft.svg`
- `output/figure5A_gpt_components_assembled.svg`
- `output/figure5A_coherent_with_BC_draft.svg`

`figure5A_coherent_with_BC_draft.svg` is the latest schematic draft intended to work coherently with the current Figure 5B/5C panels.

## Caption Helper

`update_figure5_caption_docx.py` is an OOXML helper used to update the Figure 5 caption in a manuscript `.docx`. It should be treated as a local editing utility and rerun only when intentionally modifying the manuscript file.
