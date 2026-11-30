
# Defence Document Assistant — Promact Infotech Assignment

A working prototype for assisting with openly published Indian defence procurement documents.

## Features

1. Context-aware acronym resolution using a curated seven-term glossary: AoN, GSQR, QR, ToT, L1, RFI and IDDM.
2. Local PDF text extraction using PyMuPDF.
3. Short-passage summarisation using Qwen2.5-0.5B-Instruct with a trained LoRA adapter.
4. Extractive baseline summarisation.
5. Keyword-based safety screening.
6. Streamlit interface with PDF Assistant, Acronym Resolver and Summariser tabs.

## Implementation and testing

- Streamlit application launched and tested.
- Qwen2.5-0.5B base model and trained LoRA adapter loaded successfully in the application.
- Short-passage summary generation tested.
- DAP 2020 PDF text extraction tested.
- Seven glossary acronyms detected in DAP 2020.
- RFI, AoN and QR tested successfully in procurement contexts.
- Five safety-filter unit tests passed.
- Live application blocked a test containing a CONFIDENTIAL classification label.

## Model details

- Base model: Qwen/Qwen2.5-0.5B-Instruct
- Fine-tuning: supervised FP16 LoRA
- Rank: 8
- Alpha: 16
- Dropout: 0.05
- Target modules: q_proj and v_proj
- Epochs: 3
- Learning rate: 0.0002
- Trainable parameters: 540,672 of 494,573,440 (approximately 0.1093%).

This is FP16 LoRA, not QLoRA. The acronym resolver uses a curated glossary and is not a separately fine-tuned model.

## Installation

Run from the project_source directory:

    pip install -r requirements.txt
    streamlit run app.py

The base model is not bundled. An internet connection may be needed for its first download. Local inference requires the model to be available on the machine.

## Dataset

Primary source: Defence Acquisition Procedure 2020, Ministry of Defence, Government of India.

- 691 PDF pages.
- Approximately 1.38 million extracted characters.
- 677 pages yielded extracted text.
- 376 retained summary examples.
- 301 training, 37 validation and 38 test examples.

## Evaluation

Human review of 38 INT8 summaries:
- 32 supported (84.2%).
- 4 unsupported (10.5%).
- 2 uncertain (5.3%).

Completeness:
- 3 good (7.9%).
- 31 partial (81.6%).
- 4 poor (10.5%).

The 100-item starter evaluation reported 94% acronym exact-match accuracy. Its ambiguous subset contained 29 examples, with 89.66% exact-match accuracy.

ROUGE measures reference overlap, not factual accuracy. See the evaluation files and final report for details.

## Limitations

- Summarisation input is limited to 900 tokens; longer input is truncated.
- A tested summary omitted an important source condition.
- Full-document chunking and aggregation are not implemented.
- PDF tables and scanned pages may extract incorrectly.
- The safety filter is a basic keyword guardrail, not a security boundary.
- Fully offline operation with networking disabled has not been independently validated.
- Human verification against the original document is required.

## Responsible use

Use only openly published and permitted documents. Never upload classified, restricted, confidential, leaked or operational material. Verify generated content against the original source.

## Primary source

Defence Acquisition Procedure 2020:
https://www.ddpmod.gov.in/sites/default/files/2024-02/dap-2020-11-nov-21_0_0.pdf


## Latest preliminary evaluation

A 50-passage summarisation comparison was run on a Tesla T4 using the fine-tuned Qwen2.5-0.5B LoRA model, untrained Qwen2.5-0.5B, untrained Qwen2.5-7B-Instruct in 4-bit NF4, and a lead-sentence extractive baseline. Results are stored under `evaluation/`.

**Important:** The 50 reference summaries are unverified extractive drafts. ROUGE values are preliminary lexical-overlap measurements, not validated factuality or real-world quality scores. The 100-item starter test set is synthetic. See `reports/Final_Project_Report.md` and `model_card.md` for details and limitations.


## Published model adapter

The trained LoRA adapter and model card are publicly available on Hugging Face:

https://huggingface.co/rajd007/promact-defence-document-assistant

The adapter requires the `Qwen/Qwen2.5-0.5B-Instruct` base model for inference.
