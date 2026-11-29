import argparse
from src.safety import check_scope
from src.acronyms import find_acronyms, resolve_acronym
from src.pdf_utils import extract_pdf_text
from src.summarizer import extractive_summary

def main():
    p = argparse.ArgumentParser(description="Offline Defence Document Assistant baseline")
    p.add_argument("--text", help="Input sentence/passage")
    p.add_argument("--pdf", help="Path to permitted public PDF")
    p.add_argument("--term", help="Acronym to resolve")
    args = p.parse_args()
    text = extract_pdf_text(args.pdf) if args.pdf else (args.text or "")
    ok, msg = check_scope(text)
    if not ok:
        print("REFUSED:", msg)
        return
    if args.term:
        print(resolve_acronym(text, args.term))
    else:
        print("ACRONYMS:")
        for item in find_acronyms(text):
            print(item)
        print("\nSUMMARY:")
        print(extractive_summary(text, max_words=120))

if __name__ == "__main__":
    main()
