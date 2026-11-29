# Offline Defence Document Assistant — Technical Report

## 1. Task and scope
Describe the two tasks: contextual acronym expansion and summaries of no more than 120 words. State that only permitted public documents were used and list exclusions.

## 2. Data provenance and preparation
For each source, provide title, official URL, version/date, download date, licence/terms, checksum and use. Explain PDF extraction, table handling, header/footer removal, cleaning, deduplication and versioning. Describe exact and near-duplicate checks. Explain how test items were kept separate from training data.

## 3. Method
Describe rule/retrieval baseline, base SLM, optional LoRA/QLoRA settings, quantisation, local/offline setup, refusal design and limitations. Distinguish implemented features from planned work.

## 4. Results
| Baseline | Acronym exact match | Ambiguous accuracy | ROUGE-L/BERTScore | Human hallucination rate | Latency |
|---|---:|---:|---:|---:|---:|
| Rule/extractive | MEASURE | MEASURE | MEASURE | HUMAN REVIEW | MEASURE |
| Small base model | MEASURE | MEASURE | MEASURE | HUMAN REVIEW | MEASURE |
| 7B–14B open model | MEASURE | MEASURE | MEASURE | HUMAN REVIEW | MEASURE |

Report sample sizes, confidence/uncertainty where appropriate, machine, GPU memory, CPU speed and quantisation quality changes. Do not insert estimates or fabricated results.

## 5. Error analysis, safety and limitations
Show representative successes and failures. Report all refusal-test outcomes and failures. Explain unsupported-fact annotation protocol and human review.

## 6. Conclusion and next steps
State exactly what works, what remains incomplete, and what would be improved with more data/compute.

## Appendix: source register
Attach the completed `data_sources.csv`.
