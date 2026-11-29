from src.acronyms import resolve_acronym
def test_aon():
    r = resolve_acronym("AoN was accorded by the competent authority for procurement.", "AoN")
    assert r["expansion"] == "Acceptance of Necessity"
def test_qr_context_required():
    r = resolve_acronym("Please scan the QR code.", "QR")
    assert r["status"] == "ambiguous"
