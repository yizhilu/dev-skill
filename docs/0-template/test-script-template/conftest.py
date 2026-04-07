import os
from typing import Any

import pytest
import requests


def _get_required_env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


@pytest.fixture(scope="session")
def base_url() -> str:
    return _get_required_env("BASE_URL", "http://127.0.0.1:9999")


@pytest.fixture(scope="session")
def auth_token() -> str:
    token = os.getenv("TEST_AUTH_TOKEN", "")
    if token:
        return token
    return ""


@pytest.fixture(scope="session")
def login_path() -> str:
    return os.getenv("TEST_LOGIN_PATH", "/auth/oauth2/token")


@pytest.fixture(scope="session")
def login_username() -> str:
    return os.getenv("TEST_USERNAME", "")


@pytest.fixture(scope="session")
def login_password() -> str:
    return os.getenv("TEST_PASSWORD", "")


@pytest.fixture(scope="session")
def login_client_id() -> str:
    return os.getenv("TEST_CLIENT_ID", "test")


@pytest.fixture(scope="session")
def login_client_secret() -> str:
    return os.getenv("TEST_CLIENT_SECRET", "test")


@pytest.fixture(scope="session")
def login_scope() -> str:
    return os.getenv("TEST_SCOPE", "server")


@pytest.fixture(scope="session")
def login_grant_type() -> str:
    return os.getenv("TEST_GRANT_TYPE", "password")


@pytest.fixture(scope="session")
def authorization_basic() -> str:
    return os.getenv("TEST_BASIC_AUTH", "Basic dGVzdDp0ZXN0")


@pytest.fixture(scope="session")
def session(auth_token: str) -> requests.Session:
    client = requests.Session()
    client.headers.update(
        {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
    )
    if auth_token:
        client.headers["Authorization"] = f"Bearer {auth_token}"
    return client


@pytest.fixture(scope="session")
def ensure_login_token(
    base_url: str,
    session: requests.Session,
    auth_token: str,
    login_path: str,
    login_username: str,
    login_password: str,
    login_client_id: str,
    login_client_secret: str,
    login_scope: str,
    login_grant_type: str,
    authorization_basic: str,
) -> str:
    if auth_token:
        return auth_token

    if not login_username or not login_password:
        return ""

    login_url = f"{base_url.rstrip('/')}/{login_path.lstrip('/')}"
    payload = {
        "username": login_username,
        "password": login_password,
        "grant_type": login_grant_type,
        "scope": login_scope,
    }
    if login_client_id:
        payload["client_id"] = login_client_id
    if login_client_secret:
        payload["client_secret"] = login_client_secret

    headers = {"Authorization": authorization_basic}
    response = session.post(login_url, data=payload, headers=headers, timeout=10)
    response.raise_for_status()
    body = response.json()
    assert isinstance(body, dict)
    assert body.get("token_type") == "Bearer"
    token = body.get("access_token") or body.get("data", {}).get("access_token", "")
    if not token:
        raise RuntimeError("Login succeeded but no access token was found in response")
    if body.get("client_id"):
        assert body["client_id"] == login_client_id
    if body.get("username"):
        assert body["username"] == login_username
    if body.get("scope"):
        assert login_scope in body["scope"]
    session.headers["Authorization"] = f"Bearer {token}"
    return token


@pytest.fixture
def api_request(base_url: str, session: requests.Session, ensure_login_token: str):
    def _request(method: str, path: str, **kwargs: Any) -> requests.Response:
        url = f"{base_url.rstrip('/')}/{path.lstrip('/')}"
        response = session.request(method=method.upper(), url=url, timeout=10, **kwargs)
        return response

    return _request


def assert_r_success(body: dict, expected_message: str | None = None) -> dict:
    assert isinstance(body, dict)
    assert body["code"] == 0
    assert "message" in body
    assert "data" in body
    if expected_message is not None:
        assert body["message"] == expected_message
    return body["data"]


def assert_r_failure(body: dict, expected_message_contains: str | None = None) -> dict:
    assert isinstance(body, dict)
    assert body["code"] == 1
    assert "message" in body
    if expected_message_contains is not None:
        assert expected_message_contains.lower() in body["message"].lower()
    return body


def assert_page_payload(page_data: dict) -> dict:
    assert isinstance(page_data, dict)
    assert "records" in page_data
    assert "total" in page_data
    assert isinstance(page_data["records"], list)
    assert isinstance(page_data["total"], int)
    return page_data
