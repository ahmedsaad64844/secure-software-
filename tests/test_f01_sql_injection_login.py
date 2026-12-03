from conftest import login

def test_union_based_login_bypass_is_blocked(client):
    payload = (
        "x' UNION SELECT 1,'attacker','attacker@evil.com',"
        "'scrypt:32768:8:1$fake$fakehash','admin'-- -"
    )
    resp = login(client, payload, "hack123")
    assert b"Invalid credentials" in resp.data or resp.status_code in (200, 302)
    with client.session_transaction() as sess:
        assert sess.get("user_id") is None

def test_legitimate_login_still_works(client):
    resp = login(client, "maya", "MayaPass!2026")
    with client.session_transaction() as sess:
        assert sess.get("user_id") is not None