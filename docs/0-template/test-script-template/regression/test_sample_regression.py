import pytest


@pytest.mark.regression
def test_feedback_detail_not_found(api_request):
    response = api_request("GET", "/api/feedback/detail?id=-1")

    assert response.status_code in (200, 404)
    from conftest import assert_r_failure

    body = response.json()
    assert_r_failure(body)
    assert "not found" in body["message"].lower() or "不存在" in body["message"]
