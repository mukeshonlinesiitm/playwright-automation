from playwright.sync_api import Page, Locator, expect


class DataTable:
    """Reusable component for ERP data tables/grids.

    Compose this inside any page object that has a data table.
    Handles search, pagination, row lookup, and row-level action buttons.

    Selectors are PLACEHOLDERS — update after inspecting the real table markup.
    Pass table_root_selector to scope all queries to the specific table on the page.
    """

    # Adjust these to match the ERP's actual table markup
    SEARCH_INPUT  = "input[placeholder*='Search'], input[type='search'], #searchInput, [data-testid='search-input']"
    SEARCH_BUTTON = "button:has-text('Search'), button[data-testid='btn-search']"
    ADD_NEW_BTN   = "button:has-text('Add'), button:has-text('New'), [data-testid='btn-add'], .btn-add-new"
    REFRESH_BTN   = "button:has-text('Refresh'), [data-testid='btn-refresh']"
    ROWS          = "tbody tr"
    NO_DATA_MSG   = ".no-data, td.dataTables_empty, .p-datatable-emptymessage, [data-testid='no-records']"
    PAGINATION    = ".pagination-info, .dataTables_info, .p-paginator-current"

    # Per-row actions — scoped relative to the row locator
    ROW_EDIT_BTN   = "button:has-text('Edit'), a:has-text('Edit'), [data-testid='btn-edit'], .btn-edit"
    ROW_DELETE_BTN = "button:has-text('Delete'), a:has-text('Delete'), [data-testid='btn-delete'], .btn-delete"
    ROW_VIEW_BTN   = "button:has-text('View'), a:has-text('View'), [data-testid='btn-view'], .btn-view"

    # Pagination controls
    NEXT_PAGE_BTN = "[aria-label='Next Page'], .page-item:last-child .page-link, .p-paginator-next"
    PREV_PAGE_BTN = "[aria-label='Previous Page'], .page-item:first-child .page-link, .p-paginator-prev"

    def __init__(self, page: Page, table_root_selector: str = "table, .p-datatable, [data-testid='data-table']") -> None:
        self.page = page
        self._root_sel = table_root_selector

    def _root(self) -> Locator:
        return self.page.locator(self._root_sel)

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def search(self, keyword: str) -> None:
        search = self.page.locator(self.SEARCH_INPUT)
        search.triple_click()
        search.fill(keyword)
        try:
            self.page.locator(self.SEARCH_BUTTON).click(timeout=2_000)
        except Exception:
            search.press("Enter")
        self._wait_for_table_update()

    def clear_search(self) -> None:
        search = self.page.locator(self.SEARCH_INPUT)
        search.triple_click()
        search.fill("")
        search.press("Enter")
        self._wait_for_table_update()

    # ------------------------------------------------------------------
    # Row Access
    # ------------------------------------------------------------------

    def get_row_count(self) -> int:
        return self._root().locator(self.ROWS).count()

    def get_row_by_text(self, text: str) -> Locator:
        return self._root().locator(f"tr:has-text('{text}')")

    def get_row_by_index(self, index: int) -> Locator:
        return self._root().locator(self.ROWS).nth(index)

    def get_cell_text(self, row_text: str, col_index: int) -> str:
        row = self.get_row_by_text(row_text)
        return row.locator("td").nth(col_index).inner_text().strip()

    def get_all_values_in_column(self, col_index: int) -> list[str]:
        rows = self._root().locator(self.ROWS)
        count = rows.count()
        return [rows.nth(i).locator("td").nth(col_index).inner_text().strip() for i in range(count)]

    # ------------------------------------------------------------------
    # Row-level Actions
    # ------------------------------------------------------------------

    def click_edit_in_row(self, row_text: str) -> None:
        self.get_row_by_text(row_text).locator(self.ROW_EDIT_BTN).click()

    def click_delete_in_row(self, row_text: str) -> None:
        self.get_row_by_text(row_text).locator(self.ROW_DELETE_BTN).click()

    def click_view_in_row(self, row_text: str) -> None:
        self.get_row_by_text(row_text).locator(self.ROW_VIEW_BTN).click()

    def click_action_in_row(self, row_text: str, action_label: str) -> None:
        """Generic: click any action button by its label text within a row."""
        self.get_row_by_text(row_text).locator(f"button:has-text('{action_label}'), a:has-text('{action_label}')").click()

    # ------------------------------------------------------------------
    # Toolbar Actions
    # ------------------------------------------------------------------

    def click_add_new(self) -> None:
        self.page.locator(self.ADD_NEW_BTN).click()

    def click_refresh(self) -> None:
        self.page.locator(self.REFRESH_BTN).click()
        self._wait_for_table_update()

    # ------------------------------------------------------------------
    # Sorting
    # ------------------------------------------------------------------

    def sort_by_column(self, column_header_text: str) -> None:
        self.page.locator(f"th:has-text('{column_header_text}')").click()
        self._wait_for_table_update()

    # ------------------------------------------------------------------
    # Pagination
    # ------------------------------------------------------------------

    def go_to_next_page(self) -> None:
        self.page.locator(self.NEXT_PAGE_BTN).click()
        self._wait_for_table_update()

    def go_to_prev_page(self) -> None:
        self.page.locator(self.PREV_PAGE_BTN).click()
        self._wait_for_table_update()

    def go_to_page(self, page_number: int) -> None:
        self.page.locator(f"[aria-label='Page {page_number}'], .page-link:has-text('{page_number}')").click()
        self._wait_for_table_update()

    def get_pagination_info(self) -> str:
        return self.page.locator(self.PAGINATION).inner_text().strip()

    # ------------------------------------------------------------------
    # Assertions
    # ------------------------------------------------------------------

    def assert_record_visible(self, text: str, timeout: int = 10_000) -> None:
        expect(self.get_row_by_text(text)).to_be_visible(timeout=timeout)

    def assert_record_not_visible(self, text: str) -> None:
        expect(self.get_row_by_text(text)).to_be_hidden()

    def assert_no_records(self, timeout: int = 10_000) -> None:
        expect(self.page.locator(self.NO_DATA_MSG)).to_be_visible(timeout=timeout)

    def assert_table_visible(self, timeout: int = 15_000) -> None:
        expect(self._root()).to_be_visible(timeout=timeout)

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _wait_for_table_update(self, timeout: int = 10_000) -> None:
        """Wait for the table to finish loading after search/sort/paginate."""
        try:
            self.page.locator(".ajax-loader, .spinner-border, .p-progress-spinner").wait_for(
                state="hidden", timeout=timeout
            )
        except Exception:
            pass
