import json
import os
from collections.abc import Iterator
from urllib.parse import urlparse

import pytest
from dotenv import load_dotenv
from playwright.sync_api import Browser, Page, Playwright

from clients.api_client import AppFollowApiClient
from pages.login_page import LoginPage
from pages.watch_apps_page import WatchAppsPage

load_dotenv(".env")
BASE_URL = os.getenv("APPFOLLOW_BASE_URL", "https://watch.appfollow.io").rstrip("/")


def _require_credentials() -> tuple[str, str]:
    email = os.getenv("APPFOLLOW_EMAIL")
    password = os.getenv("APPFOLLOW_PASSWORD")
    if not email or not password:
        raise pytest.UsageError("APPFOLLOW_EMAIL and APPFOLLOW_PASSWORD must be set")
    return email, password


def _workspace_name(page: Page) -> str:
    try:
        return urlparse(page.url).path.split("/apps/")[1].split("/")[0]
    except IndexError as error:
        raise AssertionError(f"Cannot determine workspace from URL {page.url!r}") from error


def _workspace_apps_id(page: Page, workspace_name: str) -> int:
    for cookie in page.context.cookies():
        if cookie.get("name") != "integrations_perf_buckets":
            continue
        cookie_value = cookie.get("value")
        if not cookie_value:
            break
        buckets = json.loads(cookie_value)
        if not buckets:
            break
        _, apps_id = next(reversed(buckets)).split("_", maxsplit=1)
        return int(apps_id)

    response = page.context.request.get(f"{BASE_URL}/client-api/v1/workspace/collection")
    if not response.ok:
        raise AssertionError(
            f"Cannot load workspace collection: {response.status} {response.text()}"
        )
    collection = response.json()["collections"].get(workspace_name)
    if not collection:
        raise AssertionError(f"Workspace {workspace_name!r} is missing from collection API")
    return int(collection["collectionId"])


@pytest.fixture
def appfollow_page(
        playwright: Playwright, pytestconfig: pytest.Config
) -> Iterator[Page]:
    browser: Browser = playwright.chromium.launch(
        headless=not pytestconfig.getoption("headed"),
        slow_mo=pytestconfig.getoption("slowmo"),
    )
    context = browser.new_context()
    page = context.new_page()
    email, password = _require_credentials()
    LoginPage(page, BASE_URL).log_in(email, password)
    workspace_name = _workspace_name(page)
    apps_id = _workspace_apps_id(page, workspace_name)
    api = AppFollowApiClient(context.request, BASE_URL)
    api.clear_apps(apps_id)
    page.goto(f"{BASE_URL}/apps/{workspace_name}", wait_until="domcontentloaded")
    try:
        yield page
    finally:
        api.clear_apps(apps_id)
        context.close()
        browser.close()
