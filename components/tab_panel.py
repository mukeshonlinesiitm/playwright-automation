from playwright.sync_api import Page, expect


class TabPanel:
    """Reusable tab panel component for multi-tab ERP screens.

    Handles tab switching, active-tab assertion, and tab visibility.
    Works with Bootstrap nav-tabs, PrimeNG p-tabview, and custom tab implementations.
    Selectors are PLACEHOLDERS — update after inspecting the real tab markup.
    """

    TAB_HEADER  = ".nav-tabs .nav-link, .p-tabview-nav li, [role='tab']"
    ACTIVE_TAB  = ".nav-tabs .nav-link.active, .p-tabview-nav li.p-highlight, [role='tab'][aria-selected='true']"
    TAB_CONTENT = ".tab-content .tab-pane.active, .p-tabview-panels .p-tabview-panel, [role='tabpanel']"

    def __init__(self, page: Page, container_selector: str = "body") -> None:
        self.page = page
        self._container = container_selector

    def switch_to(self, tab_name: str) -> None:
        """Click the tab with the given label and wait for its content to load."""
        self.page.locator(self._container).locator(
            f"[role='tab']:has-text('{tab_name}'), .nav-link:has-text('{tab_name}'), .p-tabview-nav li:has-text('{tab_name}')"
        ).click()
        self._wait_for_tab_content()

    def assert_active_tab(self, tab_name: str) -> None:
        expect(
            self.page.locator(self._container).locator(self.ACTIVE_TAB)
        ).to_contain_text(tab_name)

    def get_all_tab_names(self) -> list[str]:
        tabs = self.page.locator(self._container).locator(self.TAB_HEADER)
        count = tabs.count()
        return [tabs.nth(i).inner_text().strip() for i in range(count)]

    def assert_tab_visible(self, tab_name: str) -> None:
        expect(
            self.page.locator(self._container).locator(
                f"[role='tab']:has-text('{tab_name}'), .nav-link:has-text('{tab_name}')"
            )
        ).to_be_visible()

    def _wait_for_tab_content(self, timeout: int = 10_000) -> None:
        try:
            self.page.locator(".ajax-loader, .spinner-border").wait_for(state="hidden", timeout=timeout)
        except Exception:
            pass
