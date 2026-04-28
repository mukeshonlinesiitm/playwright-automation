from playwright.sync_api import Page, Locator, expect


class ModalForm:
    """Reusable component for ERP modal/drawer forms.

    Handles open/close detection, field filling, save, cancel,
    and validation error assertions.

    Compose this inside any page object that uses modal forms for Add/Edit.
    Selectors are PLACEHOLDERS — update after inspecting the real modal markup.
    """

    MODAL_WRAPPER   = ".modal.show, [role='dialog'][aria-modal='true'], .p-dialog, .p-sidebar"
    MODAL_TITLE     = ".modal-title, .p-dialog-title, [data-testid='modal-title'], .drawer-title"
    SAVE_BTN        = "button:has-text('Save'), button[type='submit'].btn-primary, [data-testid='btn-save'], .p-dialog .p-button-primary"
    CANCEL_BTN      = "button:has-text('Cancel'), .btn-secondary:has-text('Cancel'), [data-testid='btn-cancel']"
    CLOSE_BTN       = ".btn-close, [aria-label='Close'], .p-dialog-header-close"
    VALIDATION_MSG  = ".invalid-feedback, .p-error, .field-error, [data-testid='validation-error']"

    def __init__(self, page: Page) -> None:
        self.page = page

    def _modal(self) -> Locator:
        return self.page.locator(self.MODAL_WRAPPER)

    # ------------------------------------------------------------------
    # State
    # ------------------------------------------------------------------

    def assert_open(self, timeout: int = 10_000) -> None:
        expect(self._modal()).to_be_visible(timeout=timeout)

    def assert_closed(self, timeout: int = 10_000) -> None:
        expect(self._modal()).to_be_hidden(timeout=timeout)

    def get_title(self) -> str:
        return self.page.locator(self.MODAL_TITLE).inner_text().strip()

    # ------------------------------------------------------------------
    # Field Interactions
    # ------------------------------------------------------------------

    def fill_text(self, selector: str, value: str) -> None:
        """Triple-click to clear then fill — reliable for ERP text inputs."""
        field = self.page.locator(selector)
        field.scroll_into_view_if_needed()
        field.triple_click()
        field.fill(value)

    def select_option(self, selector: str, label: str) -> None:
        """Select from a native <select> by visible text."""
        self.page.locator(selector).select_option(label=label)

    def select_primeng_dropdown(self, trigger_selector: str, option_label: str) -> None:
        """Handle PrimeNG p-dropdown: click trigger → select option from overlay."""
        self.page.locator(trigger_selector).click()
        self.page.locator(f".p-dropdown-item:has-text('{option_label}')").click()

    def select_searchable_dropdown(self, trigger_selector: str, search_text: str, option_label: str) -> None:
        """Handle searchable dropdowns (select2, p-autocomplete): click → type → pick."""
        self.page.locator(trigger_selector).click()
        self.page.locator(trigger_selector).type(search_text)
        self.page.locator(f"[role='option']:has-text('{option_label}'), li:has-text('{option_label}')").first.click()

    def fill_date(self, selector: str, date_str: str) -> None:
        """Fill a date input field (format: DD/MM/YYYY or as required by the ERP)."""
        field = self.page.locator(selector)
        field.triple_click()
        field.fill(date_str)
        field.press("Tab")

    def get_field_value(self, selector: str) -> str:
        return self.page.locator(selector).input_value()

    def check_checkbox(self, selector: str) -> None:
        cb = self.page.locator(selector)
        if not cb.is_checked():
            cb.click()

    def uncheck_checkbox(self, selector: str) -> None:
        cb = self.page.locator(selector)
        if cb.is_checked():
            cb.click()

    # ------------------------------------------------------------------
    # Submit / Cancel
    # ------------------------------------------------------------------

    def submit(self) -> None:
        """Click Save and wait for the modal to close and AJAX to settle."""
        self.page.locator(self.SAVE_BTN).click()
        self.assert_closed()
        self._wait_for_ajax()

    def cancel(self) -> None:
        """Click Cancel and wait for the modal to close."""
        self.page.locator(self.CANCEL_BTN).click()
        self.assert_closed()

    def close(self) -> None:
        """Click the X close button and wait for the modal to close."""
        self.page.locator(self.CLOSE_BTN).click()
        self.assert_closed()

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def assert_validation_error_visible(self, timeout: int = 5_000) -> None:
        """Assert that at least one validation error message is visible."""
        expect(self.page.locator(self.VALIDATION_MSG).first).to_be_visible(timeout=timeout)

    def assert_field_error(self, field_selector: str, expected_message: str) -> None:
        """Assert a specific validation message near a specific field."""
        field = self.page.locator(field_selector)
        error_locator = field.locator("xpath=following-sibling::*[contains(@class,'invalid-feedback') or contains(@class,'p-error')]")
        expect(error_locator).to_contain_text(expected_message)

    def assert_modal_still_open(self) -> None:
        """Verify the modal did NOT close (e.g., after a failed save attempt)."""
        expect(self._modal()).to_be_visible()

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _wait_for_ajax(self, timeout: int = 15_000) -> None:
        try:
            self.page.locator(".ajax-loader, .spinner-border, .p-progress-spinner").wait_for(
                state="hidden", timeout=timeout
            )
        except Exception:
            pass
