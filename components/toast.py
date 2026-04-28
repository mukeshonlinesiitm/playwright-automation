from playwright.sync_api import Page, Locator, expect


class Toast:
    """Reusable toast / snackbar notification component.

    Handles success, error, warning, and info toasts.
    Selectors cover Bootstrap toasts, PrimeNG p-toast, and custom implementations.
    """

    SUCCESS = ".toast-success, .alert-success, [data-testid='toast-success'], .p-toast-message-success"
    ERROR   = ".toast-error, .alert-danger, [data-testid='toast-error'], .p-toast-message-error"
    WARNING = ".toast-warning, .alert-warning, [data-testid='toast-warning'], .p-toast-message-warn"
    INFO    = ".toast-info, .alert-info, [data-testid='toast-info'], .p-toast-message-info"

    def __init__(self, page: Page) -> None:
        self.page = page

    def assert_success(self, timeout: int = 10_000) -> Locator:
        locator = self.page.locator(self.SUCCESS)
        expect(locator).to_be_visible(timeout=timeout)
        return locator

    def assert_error(self, timeout: int = 10_000) -> Locator:
        locator = self.page.locator(self.ERROR)
        expect(locator).to_be_visible(timeout=timeout)
        return locator

    def assert_warning(self, timeout: int = 10_000) -> Locator:
        locator = self.page.locator(self.WARNING)
        expect(locator).to_be_visible(timeout=timeout)
        return locator

    def assert_success_contains(self, text: str, timeout: int = 10_000) -> None:
        locator = self.page.locator(self.SUCCESS)
        expect(locator).to_be_visible(timeout=timeout)
        expect(locator).to_contain_text(text)

    def assert_error_contains(self, text: str, timeout: int = 10_000) -> None:
        locator = self.page.locator(self.ERROR)
        expect(locator).to_be_visible(timeout=timeout)
        expect(locator).to_contain_text(text)

    def wait_for_dismiss(self, timeout: int = 15_000) -> None:
        """Wait for all toasts to disappear (auto-dismiss or after reading)."""
        for selector in [self.SUCCESS, self.ERROR, self.WARNING, self.INFO]:
            try:
                self.page.locator(selector).wait_for(state="hidden", timeout=timeout)
            except Exception:
                pass
