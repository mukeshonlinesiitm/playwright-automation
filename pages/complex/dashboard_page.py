"""DashboardPage — ERP home dashboard.

Handles KPI widgets, charts, and recent activity lists.
Selectors are PLACEHOLDERS — update after inspecting the real dashboard.
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.url_map import URLs


class DashboardPage(BasePage):

    URL = URLs.DASHBOARD

    # KPI card / widget selectors (update to match real markup)
    KPI_CARD         = ".kpi-card, .dashboard-widget, [data-testid='kpi-card']"
    KPI_TITLE        = ".kpi-title, .widget-title, [data-testid='kpi-title']"
    KPI_VALUE        = ".kpi-value, .widget-value, [data-testid='kpi-value']"
    CHART            = ".chart-container, canvas, [data-testid='chart']"
    RECENT_ACTIVITY  = ".recent-activity, [data-testid='recent-activity']"
    ACTIVITY_ROWS    = ".recent-activity tr, [data-testid='activity-row']"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def navigate(self) -> None:
        self.goto(self.URL)
        self.assert_dashboard_loaded()

    def assert_dashboard_loaded(self, timeout: int = 15_000) -> None:
        expect(self.page.locator(self.KPI_CARD).first).to_be_visible(timeout=timeout)

    def get_kpi_value(self, widget_name: str) -> str:
        """Get the numeric value shown on a KPI card by its title."""
        card = self.page.locator(
            f"{self.KPI_CARD}:has({self.KPI_TITLE}:has-text('{widget_name}'))"
        )
        return card.locator(self.KPI_VALUE).inner_text().strip()

    def click_widget(self, widget_name: str) -> None:
        """Click a KPI card to navigate to the detail screen."""
        self.page.locator(
            f"{self.KPI_CARD}:has({self.KPI_TITLE}:has-text('{widget_name}'))"
        ).click()
        self.wait_for_page_load()

    def assert_chart_visible(self, chart_identifier: str = "") -> None:
        locator = (
            self.page.locator(f"[data-testid='{chart_identifier}']")
            if chart_identifier
            else self.page.locator(self.CHART).first
        )
        expect(locator).to_be_visible()

    def get_recent_activity_count(self) -> int:
        return self.page.locator(self.ACTIVITY_ROWS).count()

    def assert_recent_activity_contains(self, text: str) -> None:
        expect(self.page.locator(f"{self.RECENT_ACTIVITY}:has-text('{text}')")).to_be_visible()
