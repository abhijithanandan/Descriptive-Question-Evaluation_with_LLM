try:
    from ..utils.parse import normalize_json_response
except Exception:
    from utils.parse import normalize_json_response


def test_normalize_json_response_happy_dict():
    raw = {"score": 10, "breakdown": "ok"}
    out = normalize_json_response(raw, provider="p", model="m")
    assert out["score"] == 10
    assert out["breakdown"] == "ok"


def test_normalize_json_response_corrupt():
    raw = "not a json"
    out = normalize_json_response(raw, provider="p", model="m")
    assert out.get("__parse_error__") is True
