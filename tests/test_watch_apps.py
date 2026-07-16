import base64
import logging

import pytest
from playwright.sync_api import Page
from pytest_html import extras as html_extras

from pages.watch_apps_page import WatchAppsPage
from data.sources import Source

APP_NAME = "clock"
LOGGER = logging.getLogger(__name__)


@pytest.mark.e2e
@pytest.mark.parametrize("source", list(Source), ids=lambda source: source.name.lower())
def test_user_can_add_app_from_top_source(
    appfollow_page: Page, source: Source, extras: list
) -> None:
    watch_apps_page = WatchAppsPage(appfollow_page)
    LOGGER.info("Starting add-app flow: source=%s, search=%s", source.value, APP_NAME)
    watch_apps_page.open()
    added_app_name = watch_apps_page.add_first_app_from_source(source.value, APP_NAME)
    LOGGER.info("Selected search result: %s", added_app_name)
    watch_apps_page.open()

    is_visible = watch_apps_page.is_app_visible(added_app_name)
    LOGGER.info("App is visible: %s", is_visible)
    extras.append(
        html_extras.text(
            "\n".join(
                [
                    f"Source: {source.value}",
                    f"Search query: {APP_NAME}",
                    f"Added app: {added_app_name}",
                    f"Visible: {is_visible}",
                ]
            ),
            name="Test details",
        )
    )
    extras.append(
        html_extras.png(
            base64.b64encode(appfollow_page.screenshot(full_page=True)).decode(),
            name="App list after add",
        )
    )

    assert is_visible
