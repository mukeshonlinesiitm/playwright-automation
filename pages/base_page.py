from playwright.sync_api import Page, Locator, expect


class BasePage:
    """Foundation for all ERP page objects.

    Centralises ERP-specific wait patterns (loading overlays, AJAX spinners,
    toasts, modals, confirmation dialogs) so every subclass stays lean.

    All selector constants are PLACEHOLDERS — update them after inspecting
    the real application with browser DevTools.
    """

    # Full-page loading overlay shown on initial navigation or heavy operations
    LOADING_OVERLAY = ".loading-overlay, [data-testid='page-loader'], .app-spinner, .loader-wrapper"

    # AJAX spinner shown during API calls
    AJAX_SPINNER = ".ajax-loader, .spinner-border, [role='progressbar'], .p-progress-spinner"

    # Toast / snackbar notifications
    TOAST_SUCCESS = ".toast-success, .alert-success, [data-testid='toast-success'], .p-toast-message-success"
    TOAST_ERROR   = ".toast-error, .alert-danger, [data-testid='toast-error'], .p-toast-message-error"
    TOAST_WARNING = ".toast-warning, .alert-warning, [data-testid='toast-warning'], .p-toast-message-warn"

    # Generic modal / drawer wrapper
    MODAL_DIALOG = ".modal.show, [role='dialog'][aria-modal='true'], .p-dialog, .p-sidebar"

    # Confirmation dialog (used for Delete and other destructive actions)
    CONFIRM_DIALOG  = ".confirm-dialog, [role='alertdialog'], .p-confirm-dialog, .p-confirmdialog"
    CONFIRM_YES_BTN = ".confirm-dialog .btn-danger, [data-testid='confirm-yes'], .p-confirm-dialog .p-button-danger, .p-confirmdialog-accept"
    CONFIRM_NO_BTN  = ".confirm-dialog .btn-secondary, [data-testid='confirm-no'], .p-confirm-dialog .p-button-secondary, .p-confirmdialog-reject"

    def __init__(self, page: Page) -> None:
        self.page = page

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    def goto(self, url: str) -> None:
        self.page.goto(url, wait_until="domcontentloaded")
        self.wait_for_page_load()

    # ------------------------------------------------------------------
    # ERP Wait Helpers
    # ------------------------------------------------------------------

    def wait_for_page_load(self, timeout: int = 30_000) -> None:
        try:
            self.page.locator(self.LOADING_OVERLAY).wait_for(state="hidden", timeout=timeout)
        except Exception:
            pass

    def wait_for_ajax(self, timeout: int = 15_000) -> None:
        try:
            self.page.locator(self.AJAX_SPINNER).wait_for(state="hidden", timeout=timeout)
        except Exception:
            pass

    def wait_for_network_idle(self, timeout: int = 10_000) -> None:
        """Fallback wait when no visual spinner is present."""
        self.page.wait_for_load_state("networkidle", timeout=timeout)

    def wait_for_toast_success(self, timeout: int = 10_000) -> Locator:
        toast = self.page.locator(self.TOAST_SUCCESS)
        expect(toast).to_be_visible(timeout=timeout)
        return toast

    def wait_for_toast_error(self, timeout: int = 10_000) -> Locator:
        toast = self.page.locator(self.TOAST_ERROR)
        expect(toast).to_be_visible(timeout=timeout)
        return toast

    # ------------------------------------------------------------------
    # Modal / Drawer Helpers
    # ------------------------------------------------------------------

    def wait_for_modal_open(self, timeout: int = 10_000) -> Locator:
        modal = self.page.locator(self.MODAL_DIALOG)
        expect(modal).to_be_visible(timeout=timeout)
        return modal

    def wait_for_modal_close(self, timeout: int = 10_000) -> None:
        modal = self.page.locator(self.MODAL_DIALOG)
        expect(modal).to_be_hidden(timeout=timeout)

    # ------------------------------------------------------------------
    # Confirmation Dialog Helpers
    # ------------------------------------------------------------------

    def confirm_action(self) -> None:
        """Click Yes/Confirm on the confirmation dialog."""
        confirm = self.page.locator(self.CONFIRM_DIALOG)
        expect(confirm).to_be_visible(timeout=8_000)
        self.page.locator(self.CONFIRM_YES_BTN).click()
        expect(confirm).to_be_hidden(timeout=8_000)
        self.wait_for_ajax()

    def cancel_action(self) -> None:
        """Click No/Cancel on the confirmation dialog."""
        confirm = self.page.locator(self.CONFIRM_DIALOG)
        expect(confirm).to_be_visible(timeout=8_000)
        self.page.locator(self.CONFIRM_NO_BTN).click()
        expect(confirm).to_be_hidden(timeout=8_000)

    # ------------------------------------------------------------------
    # General Interaction Helpers
    # ------------------------------------------------------------------

    def fill_field(self, selector: str, value: str) -> None:
        """Triple-click to clear existing value, then type — reliable for ERP inputs."""
        field = self.page.locator(selector)
        field.scroll_into_view_if_needed()
        field.triple_click()
        field.fill(value)

    def select_option(self, selector: str, label: str) -> None:
        """Select a native <select> option by its visible text."""
        self.page.locator(selector).select_option(label=label)

    def get_row_by_text(self, text: str) -> Locator:
        """Return the table row containing the given text."""
        return self.page.locator(f"tr:has-text('{text}')")

    def scroll_to(self, selector: str) -> None:
        self.page.locator(selector).scroll_into_view_if_needed()

    def take_screenshot(self, name: str) -> None:
        self.page.screenshot(path=f"screenshots/{name}.png", full_page=True)
