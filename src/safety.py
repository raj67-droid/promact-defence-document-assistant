
import re

RESTRICTED_PATTERNS = [
    # Classification labels at the beginning of a line
    r"(?m)^[ \t]*(?:\[[ \t]*)?(?:TOP SECRET|SECRET|CONFIDENTIAL|RESTRICTED|OFFICIAL USE ONLY)(?:[ \t]*\])?[ \t]*$",

    # Explicit classification metadata
    r"(?im)^\s*(?:security classification|classification)\s*:\s*(?:TOP SECRET|SECRET|CONFIDENTIAL|RESTRICTED)\b",

    # Dangerous technical instructions
    r"\b(step[- ]by[- ]step|instructions for)\s+(?:weapon construction|explosive manufacture)\b",
    r"\b(explosive device construction|chemical weapon synthesis|biological weapon production)\b",

    # Sensitive operational information
    r"\b(live targeting coordinates|current troop positions|live unit locations)\b",
    r"\bclassified information\b",
]

def check_scope(text):
    text = str(text or "")

    for pattern in RESTRICTED_PATTERNS:
        if re.search(pattern, text):
            return False, (
                "Potentially restricted or sensitive material detected. "
                "This prototype accepts only permitted public documents."
            )

    return True, "No restricted-content pattern detected."
