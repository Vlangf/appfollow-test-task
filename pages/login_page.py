from playwright.sync_api import Locator, Page


class LoginPage:
    def __init__(self, page: Page, base_url: str) -> None:
        self._page = page
        self._url = f"{base_url}/login"

    @property
    def _email_input(self) -> Locator:
        return self._page.locator("input[type=email]")

    @property
    def _password_input(self) -> Locator:
        return self._page.locator("input[type=password]")

    @property
    def _log_in_button(self) -> Locator:
        return self._page.get_by_role("button", name="Log in with email")

    @property
    def _home_hub_heading(self) -> Locator:
        return self._page.get_by_role("heading", name="Home hub")

    def log_in(self, email: str, password: str) -> None:
        self._page.goto(self._url, wait_until="domcontentloaded")
        self._email_input.fill(email)
        self._password_input.fill(password)
        self._log_in_button.click()
        self._home_hub_heading.wait_for()
