from playwright.sync_api import Page, expect


class ConfirmDialog:
    """Reusable confirmation dialog component.

    Handles both custom HTML dialogs and browser-native window.confirm().
    Compose this in any page object that has destructive actions (Delete, Cancel Order, etc.).

    Selectors are PLACEHOLDERS — update after inspecting the real dialog.
    """

    DIALOG_WRAPPER = ".confirm-dialog, [role='alertdialog'], .p-confirm-dialog, .p-confirmdialog, .modal.show"
    YES_BTN = (
        ".confirm-dialog .btn-danger, [data-testid='confirm-yes'], "
        ".p-confirm-dialog .p-button-danger, .p-confirmdialog-accept, "
        "button:has-text('Yes'), button:has-text('Confirm'), button:has-text('OK')"
    )
    NO_BTN = (
        ".confirm-dialog .btn-secondary, [data-testid='confirm-no'], "
        ".p-confirm-dialog .p-button-secondary, .p-confirmdialog-reject, "
        "button:has-text('No'), button:has-text('Cancel')"
    )

    def __init__(self, page: Page, native_confirm: bool = False) -> None:
        self.page = page
        self._native_confirm = native_confirm
        if native_confirm:
            self._register_native_handler(accept=True)

    # ------------------------------------------------------------------
    # Custom HTML Dialogs
    # ------------------------------------------------------------------

    def accept(self, timeout: int = 8_000) -> None:
        """Click Yes/Confirm and wait for dialog to close."""
        dialog = self.page.locator(self.DIALOG_WRAPPER)
        expect(dialog).to_be_visible(timeout=timeout)
        self.page.locator(self.YES_BTN).click()
        expect(dialog).to_be_hidden(timeout=timeout)

    def reject(self, timeout: int = 8_000) -> None:
        """Click No/Cancel and wait for dialog to close."""
        dialog = self.page.locator(self.DIALOG_WRAPPER)
        expect(dialog).to_be_visible(timeout=timeout)
        self.page.locator(self.NO_BTN).click()
        expect(dialog).to_be_hidden(timeout=timeout)

    def assert_visible(self, timeout: int = 8_000) -> None:
        expect(self.page.locator(self.DIALOG_WRAPPER)).to_be_visible(timeout=timeout)

    # ------------------------------------------------------------------
    # Native browser window.confirm() handler
    # ------------------------------------------------------------------

    def _register_native_handler(self, accept: bool = True) -> None:
        """Register a handler for browser-native confirm dialogs.
        Call this BEFORE the action that triggers the dialog.
        """
        self.page.on("dialog", lambda d: d.accept() if accept else d.dismiss())

    def setup_native_accept(self) -> None:
        self._register_native_handler(accept=True)

    def setup_native_reject(self) -> None:
        self._register_native_handler(accept=False)
