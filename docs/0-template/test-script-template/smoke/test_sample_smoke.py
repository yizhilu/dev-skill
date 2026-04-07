import pytest


@pytest.mark.smoke
@pytest.mark.p0
def test_feedback_list_smoke(api_request):
    response = api_request("GET", "/api/feedback/page?current=1&size=10")

    assert response.status_code == 200
    from conftest import assert_page_payload, assert_r_success

    data = assert_r_success(response.json())
    page_data = assert_page_payload(data)
    assert len(page_data["records"]) >= 0
