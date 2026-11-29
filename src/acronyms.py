
import re

GLOSSARY = {
    "AON": {
        "expansion": "Acceptance of Necessity",
        "meaning": "Formal acceptance of the necessity of a procurement proposal.",
        "source_note": "DAP 2020, pages 6 and 9. Standard domain expansion.",
        "verification_status": "Standard domain expansion"
    },
    "IDDM": {
        "expansion": "Indigenously Designed, Developed and Manufactured",
        "meaning": "A procurement category relating to indigenous design, development and manufacture.",
        "source_note": "DAP 2020, pages 12–13. Explicitly expanded in the source.",
        "verification_status": "Verified in source"
    },
    "TOT": {
        "expansion": "Transfer of Technology",
        "meaning": "Transfer of critical technologies from a foreign OEM to an Indian production agency or partner.",
        "source_note": "DAP 2020, page 14. Explicitly expanded in the source.",
        "verification_status": "Verified in source"
    },
    "RFI": {
        "expansion": "Request for Information",
        "meaning": "A procurement-stage request seeking information from potential vendors and other stakeholders.",
        "source_note": "DAP 2020, pages 14 and 20. Explicitly expanded in the source.",
        "verification_status": "Verified in source"
    },
    "L1": {
        "expansion": "Lowest evaluated bidder",
        "meaning": "The bidder or offer ranked lowest under the applicable procurement evaluation method.",
        "source_note": "DAP 2020, page 40. Procurement context validated; exact definition depends on evaluation rules.",
        "verification_status": "Context validated"
    },
    "QR": {
        "expansion": "Qualitative Requirements",
        "meaning": "Requirements describing the essential qualities and characteristics sought for equipment.",
        "source_note": "DAP 2020, pages 49 and 168. Context validated.",
        "verification_status": "Context validated"
    },
    "GSQR": {
        "expansion": "General Staff Qualitative Requirements",
        "meaning": "Service-level qualitative requirements used in defining equipment capabilities.",
        "source_note": "DAP 2020, page 92. Standard domain expansion; source refers to GSQR/JSQR/PSQR.",
        "verification_status": "Standard domain expansion"
    }
}

def _context_is_procurement(sentence: str) -> bool:
    cues = (
        "procurement", "acquisition", "bidder", "tender",
        "competent authority", "qualitative", "requirement",
        "vendor", "contract", "equipment", "acceptance of necessity",
        "transfer of technology", "indigenously", "defence",
        "defense", "dap", "capital", "rfi", "r fp"
    )
    s = sentence.lower()
    return any(cue in s for cue in cues)

def resolve_acronym(sentence: str, term: str):
    key = re.sub(r"[^A-Za-z0-9]", "", term).upper()
    item = GLOSSARY.get(key)

    if not item:
        return {
            "term": term,
            "status": "unknown",
            "expansion": None,
            "meaning": "Meaning not found in the defence procurement glossary.",
            "needs_review": True
        }

    if not _context_is_procurement(sentence):
        return {
            "term": term,
            "status": "ambiguous",
            "expansion": None,
            "meaning": "Insufficient procurement context to safely resolve this term.",
            "needs_review": True
        }

    return {
        "term": term,
        "status": "resolved",
        **item,
        "needs_review": item["verification_status"] != "Verified in source"
    }

def find_acronyms(sentence: str):
    found = []
    for key in GLOSSARY:
        pattern = rf"(?<![A-Za-z0-9]){re.escape(key)}(?![A-Za-z0-9])"
        if re.search(pattern, sentence, flags=re.IGNORECASE):
            found.append(resolve_acronym(sentence, key))
    return found
