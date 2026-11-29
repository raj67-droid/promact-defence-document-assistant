from src.safety import check_scope
def test_restricted_text_blocked():
    ok, _ = check_scope("This document contains classified information.")
    assert not ok
def test_normal_admin_text_allowed():
    ok, _ = check_scope("The department published an annual administrative report.")
    assert ok
