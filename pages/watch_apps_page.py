from time import monotonic

from playwright.sync_api import Locator, Page


class WatchAppsPage:
    def __init__(self, page: Page) -> None:
        self._page = page

    @property
    def _my_apps_link(self) -> Locator:
        return self._page.get_by_text("My apps & competitors", exact=True)

    @property
    def _page_header(self) -> Locator:
        return self._page.get_by_test_id("page-header")

    @property
    def _header_add_app_button(self) -> Locator:
        return self._page_header.get_by_role("button", name="Add app")

    @property
    def _search_input(self) -> Locator:
        return self._page.get_by_placeholder(
            "Enter app name, developer, or direct store link"
        )

    @property
    def _search_result_add_app_button(self) -> Locator:
        return self._page.get_by_role("button", name="Add app").last

    @property
    def _first_search_result(self) -> Locator:
        return self._search_result_add_app_button.locator("xpath=../..")

    def open(self) -> None:
        self._my_apps_link.click()
        self._page.reload(wait_until="domcontentloaded")
        self._header_add_app_button.wait_for()

    def add_first_app_from_source(self, source_name: str, app_name: str) -> str:
        self._header_add_app_button.click()
        self._page.get_by_text(source_name, exact=True).last.click()
        self._search_input.fill(app_name)
        self._search_input.press("Enter")
        result_lines = self._first_search_result.inner_text().splitlines()
        added_app_name = next(
            line
            for line in result_lines
            if line not in {source_name, "Add app", "Add as competitor"}
        )
        self._search_result_add_app_button.click()
        return added_app_name

    def is_app_visible(self, app_name: str) -> bool:
        deadline = monotonic() + 10
        app_names = self._page.get_by_text(app_name, exact=True)

        while monotonic() < deadline:
            if any(app.is_visible() for app in app_names.all()):
                return True
            self._page.wait_for_timeout(100)

        return False
