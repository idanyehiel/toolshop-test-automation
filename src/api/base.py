"""Shared base for all API clients."""
from playwright.sync_api import APIRequestContext, APIResponse


class BaseApi:
    """Wraps the per-worker HTTP context (base URL and JSON headers are set in conftest)."""

    def __init__(self, request: APIRequestContext):
        self.request = request

    @staticmethod
    def auth(token: str | None) -> dict:
        """Authorization header for a token; no token means an anonymous call."""
        return {"Authorization": f"Bearer {token}"} if token else {}

    @staticmethod
    def expect_json(response: APIResponse, status: int, action: str) -> dict:
        """Returns the JSON body of a setup call, failing with the server's answer if the status is unexpected."""
        assert response.status == status, f"{action} failed: {response.status} {response.text()}"
        return response.json()
