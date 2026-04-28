from playwright.sync_api import Page, Locator, expect


class Dropdown:
    """Reusable dropdown component supporting multiple ERP dropdown types.

    Covers: native <select>, PrimeNG p-dropdown, select2, and searchable autocomplete.
    Instantiate with the selector of the dropdown trigger element.
    """

    def __init__(self, page: Page) -> None:
        self.page = page

    def select_native(self, selector: str, label: str) -> None:
        """Select from a native HTML <select> element by visible text."""
        self.page.locator(selector).select_option(label=label)

    def select_primeng(self, trigger_selector: str, option_label: str) -> None:
        """PrimeNG p-dropdown: click the trigger → click the matching option."""
        self.page.locator(trigger_selector).click()
        self.page.locator(
            f".p-dropdown-item:has-text('{option_label}'), li[aria-label='{option_label}']"
        ).click()

    def select_searchable(self, trigger_selector: str, search_text: str, option_label: str) -> None:
        """Searchable dropdown (select2/p-autocomplete): click → type → pick result."""
        self.page.locator(trigger_selector).click()
        self.page.locator(trigger_selector).type(search_text, delay=50)
        self.page.locator(
            f"[role='option']:has-text('{option_label}'), li:has-text('{option_label}')"
        ).first.click()

    def get_selected_value(self, selector: str) -> str:
        """Get the currently selected value of a native <select>."""
        return self.page.locator(selector).evaluate("el => el.options[el.selectedIndex]?.text || ''")

    def get_primeng_selected_value(self, trigger_selector: str) -> str:
        """Get the displayed label of the currently selected PrimeNG dropdown option."""
        return self.page.locator(f"{trigger_selector} .p-dropdown-label").inner_text().strip()

    def assert_options_include(self, trigger_selector: str, expected_option: str) -> None:
        """Assert that the given option exists in the dropdown list."""
        self.page.locator(trigger_selector).click()
        expect(
            self.page.locator(f".p-dropdown-item:has-text('{expected_option}')")
        ).to_be_visible()
        self.page.keyboard.press("Escape")
