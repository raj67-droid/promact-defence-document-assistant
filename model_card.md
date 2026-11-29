# Model Card — Defence Document Assistant

## Model
- Base: Qwen2.5-0.5B-Instruct
- Adaptation: LoRA supervised fine-tuning
- Training format: FP16
- LoRA rank: 8; alpha: 16; dropout: 0.05
- Target modules: q_proj, v_proj
- Trainable parameters: 540,672 (about 0.1093% of 494,573,440 total)

## Intended use
A prototype for acronym assistance and short, source-grounded summaries of permitted public defence procurement documents. Outputs require human verification before operational, legal or procurement use.

## Training data
Development data was derived primarily from extracted DAP 2020 text. Summary training examples were weak-extractive drafts and screened for extraction issues. The 100-item starter test set is synthetic. Source licensing and reuse terms have not been fully verified.

## Evaluation
A preliminary 50-passage comparison against unverified extractive draft references produced:
- Fine-tuned 0.5B + LoRA: ROUGE-1 0.2503, ROUGE-2 0.0740, ROUGE-L 0.1783.
- Untrained 0.5B: 0.2178, 0.0353, 0.1500.
- Untrained Qwen2.5-7B-Instruct (4-bit NF4): 0.2558, 0.0564, 0.1734.
- Lead-sentence extractive baseline: 0.8775, 0.8703, 0.8774.

These are preliminary lexical-overlap results, not validated factuality or real-world quality scores. All systems produced 50 non-empty outputs within the 120-word limit.

## Limitations
The model may omit conditions, exceptions, figures, table content or clause references. Long input may be truncated. It can generate unsupported statements. Acronym expansions may be ambiguous or incorrect. The keyword-based safety filter is not a security boundary.

## Safety and restrictions
Use only permitted public documents. Do not rely on the model for classified, restricted, live operational, targeting, weapons-construction or other sensitive information. Human review is mandatory.

## Licensing
The base model and source document have their own licence/terms. Confirm applicable model and document reuse terms before redistribution.
