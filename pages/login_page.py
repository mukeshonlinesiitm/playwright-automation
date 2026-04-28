from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class LoginPage(BasePage):
    """Handles ERP authentication.

    Selectors are PLACEHOLDERS — update after inspecting the real login form
    in browser DevTools (F12 → element picker → look for id/name/data-testid).
    """

    # Update these selectors to match the real login form
    USERNAME_INPUT = "input[name='username'], input[type='email'], #username, [data-testid='username']"
    PASSWORD_INPUT = "input[name='password'], input[type='password'], #password, [data-testid='password']"
    SUBMIT_BUTTON  = "button[type='submit'], input[type='submit'], .btn-login, [data-testid='btn-login']"
    ERROR_MESSAGE  = ".login-error, .alert-danger, [data-testid='login-error']"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def navigate(self, login_url: str) -> None:
        self.goto(login_url)

    def login(self, username: str, password: str) -> None:
        """Fill credentials, submit, and wait for post-login redirect."""
        self.page.locator(self.USERNAME_INPUT).fill(username)
        self.page.locator(self.PASSWORD_INPUT).fill(password)
        self.page.locator(self.SUBMIT_BUTTON).click()
        self.wait_for_page_load()
        # After login the ERP redirects to dashboard — username field should be gone
        expect(self.page.locator(self.USERNAME_INPUT)).to_be_hidden(timeout=20_000)

    def assert_login_error_visible(self) -> None:
        expect(self.page.locator(self.ERROR_MESSAGE)).to_be_visible()

    def is_logged_in(self) -> bool:
        return self.page.locator(self.USERNAME_INPUT).is_hidden()
