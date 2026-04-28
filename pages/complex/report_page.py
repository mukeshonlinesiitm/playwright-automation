"""ReportPage — ERP report screens.

Typical layout:
  [Filter Form: date range, dropdowns]
  [Run Report Button]
  [Results Table]
  [Export to Excel / PDF]

Selectors are PLACEHOLDERS — update per report screen.
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from components.data_table import DataTable
from components.toast import Toast
from utils.url_map import URLs


class ReportPage(BasePage):

    URL = URLs.INVENTORY_REPORT

    # Filter form selectors
    DATE_FROM_INPUT  = "input[name='dateFrom'], #dateFrom, [data-testid='date-from']"
    DATE_TO_INPUT    = "input[name='dateTo'],   #dateTo,   [data-testid='date-to']"
    FILTER_DROPDOWN  = "select[name='filter'],  #reportFilter"
    RUN_REPORT_BTN   = "button:has-text('Run'), button:has-text('Generate'), [data-testid='btn-run-report']"
    EXPORT_EXCEL_BTN = "button:has-text('Excel'), [data-testid='btn-export-excel']"
    EXPORT_PDF_BTN   = "button:has-text('PDF'),   [data-testid='btn-export-pdf']"
    TOTAL_ROW        = "tfoot tr, .report-total, [data-testid='report-total']"

    def __init__(self, page: Page, url: str = "") -> None:
        super().__init__(page)
        self.result_table = DataTable(page)
        self.toast        = Toast(page)
        if url:
            self.URL = url

    def navigate(self) -> None:
        self.goto(self.URL)

    # ------------------------------------------------------------------
    # Filters
    # ------------------------------------------------------------------

    def set_date_range(self, date_from: str, date_to: str) -> None:
        self.fill_field(self.DATE_FROM_INPUT, date_from)
        self.fill_field(self.DATE_TO_INPUT, date_to)

    def set_filter(self, label: str) -> None:
        self.page.locator(self.FILTER_DROPDOWN).select_option(label=label)

    def run_report(self) -> None:
        self.page.locator(self.RUN_REPORT_BTN).click()
        self.wait_for_ajax()
        self.result_table.assert_table_visible()

    # ------------------------------------------------------------------
    # Results
    # ------------------------------------------------------------------

    def get_result_count(self) -> int:
        return self.result_table.get_row_count()

    def assert_total_contains(self, expected_text: str) -> None:
        expect(self.page.locator(self.TOTAL_ROW)).to_contain_text(expected_text)

    def assert_record_in_results(self, text: str) -> None:
        self.result_table.assert_record_visible(text)

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    def export_to_excel(self) -> None:
        with self.page.expect_download() as download_info:
            self.page.locator(self.EXPORT_EXCEL_BTN).click()
        download = download_info.value
        assert download.suggested_filename.endswith((".xlsx", ".xls", ".csv"))

    def export_to_pdf(self) -> None:
        with self.page.expect_download() as download_info:
            self.page.locator(self.EXPORT_PDF_BTN).click()
        download = download_info.value
        assert download.suggested_filename.endswith(".pdf")
