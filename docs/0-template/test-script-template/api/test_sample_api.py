import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def load_payload(filename: str) -> dict:
    with (DATA_DIR / filename).open("r", encoding="utf-8") as file:
        return json.load(file)


def test_create_feedback_success(api_request):
    payload = load_payload("sample_create_payload.json")

    response = api_request("POST", "/api/feedback", json=payload)

    assert response.status_code == 200
    from conftest import assert_r_success

    data = assert_r_success(response.json())
    assert data["title"] == payload["title"]


def test_create_feedback_invalid_param(api_request):
    payload = load_payload("sample_create_payload.json")
    payload["title"] = ""

    response = api_request("POST", "/api/feedback", json=payload)

    assert response.status_code in (200, 400, 422)
    from conftest import assert_r_failure

    assert_r_failure(response.json(), "title")


def test_feedback_page_success(api_request):
    response = api_request("GET", "/api/feedback/page?current=1&size=10")

    assert response.status_code == 200
    from conftest import assert_page_payload, assert_r_success

    data = assert_r_success(response.json())
    page_data = assert_page_payload(data)
    assert len(page_data["records"]) <= 10
