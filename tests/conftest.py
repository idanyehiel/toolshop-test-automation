"""Shared setup: health check, report environment info, API clients and per-test data fixtures."""
import os
from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext, Playwright, sync_playwright

from config.settings import settings
from src.api.carts import CartsApi
from src.api.checkout import CheckoutApi
from src.api.contact import ContactApi
from src.api.products import ProductsApi
from src.api.users import UsersApi
from src.data.factories import new_user

HEALTH_CHECK_TIMEOUT_MS = 15_000
ENVIRONMENT_DOWN_EXIT_CODE = 3


def _is_xdist_worker(config: pytest.Config) -> bool:
    """True inside a parallel worker; run-level hooks only act on the main process."""
    return hasattr(config, "workerinput")


def _environment_problem() -> str | None:
    """Why the web app or API is unusable, or None when both respond."""
    checks = {"web app": settings.base_url, "API": f"{settings.api_url}/products"}
    with sync_playwright() as playwright:
        request = playwright.request.new_context()
        try:
            for name, url in checks.items():
                try:
                    response = request.get(url, timeout=HEALTH_CHECK_TIMEOUT_MS)
                except Exception as error:
                    return f"{name} at {url} is unreachable ({str(error).splitlines()[0]})"
                if not response.ok:
                    return f"{name} at {url} returned HTTP {response.status}"
        finally:
            request.dispose()
    return None


@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session: pytest.Session) -> None:
    """Stops the run with a clear message when the store is down, instead of reporting many red tests."""
    if _is_xdist_worker(session.config) or session.config.option.collectonly:
        return
    problem = _environment_problem()
    if problem:
        pytest.exit(f"ENVIRONMENT DOWN: {problem}", returncode=ENVIRONMENT_DOWN_EXIT_CODE)


def pytest_sessionfinish(session: pytest.Session) -> None:
    """Records which environment this run used, for the Allure report."""
    results_dir = session.config.getoption("allure_report_dir", default=None)
    if _is_xdist_worker(session.config) or not results_dir:
        return
    os.makedirs(results_dir, exist_ok=True)
    with open(os.path.join(results_dir, "environment.properties"), "w") as file:
        file.write(f"Environment={settings.env}\nWeb.URL={settings.base_url}\nAPI.URL={settings.api_url}\n")


@pytest.fixture(scope="session")
def base_url() -> str:
    """Web app URL used by pytest-playwright, so page.goto("/") opens the configured environment."""
    return settings.base_url


@pytest.fixture(scope="session")
def api_request(playwright: Playwright) -> Iterator[APIRequestContext]:
    """One HTTP context per worker for all API clients."""
    # Without Accept: application/json, validation errors come back as a 302 redirect instead of 422.
    context = playwright.request.new_context(
        base_url=settings.api_url, extra_http_headers={"Accept": "application/json"}
    )
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def users_api(api_request: APIRequestContext) -> UsersApi:
    """Users API client."""
    return UsersApi(api_request)


@pytest.fixture(scope="session")
def products_api(api_request: APIRequestContext) -> ProductsApi:
    """Products API client."""
    return ProductsApi(api_request)


@pytest.fixture(scope="session")
def carts_api(api_request: APIRequestContext) -> CartsApi:
    """Carts API client."""
    return CartsApi(api_request)


@pytest.fixture(scope="session")
def checkout_api(api_request: APIRequestContext) -> CheckoutApi:
    """Checkout API client."""
    return CheckoutApi(api_request)


@pytest.fixture(scope="session")
def contact_api(api_request: APIRequestContext) -> ContactApi:
    """Contact API client."""
    return ContactApi(api_request)


@pytest.fixture
def customer(users_api: UsersApi) -> dict:
    """A newly registered customer: the registration data (incl. password) plus its id."""
    user = new_user()
    return {**user, "id": users_api.register_id(user)}


@pytest.fixture
def customer_token(users_api: UsersApi, customer: dict) -> str:
    """A fresh access token for `customer`; tokens live 5 minutes, so they're never shared between tests."""
    return users_api.get_token(customer["email"], customer["password"])


@pytest.fixture
def cart_id(carts_api: CartsApi) -> str:
    """A new, empty cart."""
    return carts_api.create_id()
