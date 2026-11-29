import argparse, json, re
from pathlib import Path
from src.acronyms import resolve_acronym
from src.summarizer import extractive_summary
from src.safety import check_scope

def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="tests/test_set.jsonl")
    ap.add_argument("--out", default="reports/evaluation.json")
    args = ap.parse_args()
    records = [json.loads(x) for x in Path(args.data).read_text(encoding="utf-8").splitlines() if x.strip()]
    acr, amb, summary = [], [], []
    for r in records:
        if r["task"] == "acronym":
            pred = resolve_acronym(r["input"], r["term"])
            exact = norm(pred.get("expansion")) == norm(r.get("expected_expansion"))
            acr.append(exact)
            if r.get("ambiguous_case"):
                amb.append(exact)
        elif r["task"] == "summary":
            pred = extractive_summary(r["input"], max_words=120)
            summary.append({"id": r["id"], "prediction": pred,
                            "reference": r.get("reference_summary", ""),
                            "manual_hallucination_review_required": True,
                            "within_120_words": len(pred.split()) <= 120})
    result = {
        "dataset_items": len(records),
        "acronym_count": len(acr),
        "acronym_exact_match_accuracy": (sum(acr)/len(acr)) if acr else None,
        "ambiguous_count": len(amb),
        "ambiguous_exact_match_accuracy": (sum(amb)/len(amb)) if amb else None,
        "summary_count": len(summary),
        "summary_outputs": summary,
        "hallucination_rate": None,
        "hallucination_note": "Not auto-scored. Human reviewers must compare every summary against its source and annotate unsupported facts.",
        "baseline": "Rule-based acronym glossary + extractive summariser",
        "limitations": ["Starter/synthetic test records are not real-world evidence.",
                        "Other required model baselines must be run separately."]
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k != "summary_outputs"}, indent=2))

if __name__ == "__main__":
    main()
