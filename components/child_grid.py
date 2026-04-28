from playwright.sync_api import Page, Locator, expect


class ChildGrid:
    """Reusable component for nested / child grids inside ERP parent forms.

    Examples: Order Lines inside an Order form, Invoice Items inside an Invoice.
    Supports adding, editing, and deleting lines, plus totals assertions.

    Selectors are PLACEHOLDERS — update after inspecting the real child grid markup.
    """

    ADD_LINE_BTN    = "button:has-text('Add Line'), button:has-text('Add Item'), [data-testid='btn-add-line'], .btn-add-line"
    LINE_ROWS       = "tbody tr, .p-datatable-tbody tr"
    LINE_SAVE_BTN   = "button:has-text('Save'), [data-testid='btn-save-line']"
    LINE_CANCEL_BTN = "button:has-text('Cancel'), [data-testid='btn-cancel-line']"
    LINE_DELETE_BTN = "button:has-text('Remove'), button:has-text('Delete'), [data-testid='btn-delete-line'], .btn-remove-line"
    TOTAL_ROW       = "tfoot tr, .grid-total-row, [data-testid='grid-total']"

    def __init__(self, page: Page, grid_selector: str) -> None:
        self.page = page
        self._grid_sel = grid_selector

    def _grid(self) -> Locator:
        return self.page.locator(self._grid_sel)

    # ------------------------------------------------------------------
    # Line Operations
    # ------------------------------------------------------------------

    def add_line(self, **field_values: str) -> None:
        """Click Add Line, fill the inline row or popup, then save the line."""
        self._grid().locator(self.ADD_LINE_BTN).click()
        self._fill_line_fields(**field_values)
        self._save_line()

    def edit_line(self, row_index: int, **field_values: str) -> None:
        """Click Edit on a specific line row, update fields, save."""
        row = self._grid().locator(self.LINE_ROWS).nth(row_index)
        row.locator("button:has-text('Edit'), [data-testid='btn-edit-line']").click()
        self._fill_line_fields(**field_values)
        self._save_line()

    def delete_line(self, row_index: int) -> None:
        """Click Delete/Remove on a specific line row."""
        row = self._grid().locator(self.LINE_ROWS).nth(row_index)
        row.locator(self.LINE_DELETE_BTN).click()

    def get_line_count(self) -> int:
        return self._grid().locator(self.LINE_ROWS).count()

    def get_line_cell_text(self, row_index: int, col_index: int) -> str:
        row = self._grid().locator(self.LINE_ROWS).nth(row_index)
        return row.locator("td").nth(col_index).inner_text().strip()

    def get_total_text(self) -> str:
        return self._grid().locator(self.TOTAL_ROW).inner_text().strip()

    # ------------------------------------------------------------------
    # Assertions
    # ------------------------------------------------------------------

    def assert_line_count(self, expected: int) -> None:
        assert self.get_line_count() == expected, (
            f"Expected {expected} lines, got {self.get_line_count()}"
        )

    def assert_line_contains(self, row_index: int, col_index: int, expected_text: str) -> None:
        actual = self.get_line_cell_text(row_index, col_index)
        assert expected_text in actual, f"Expected '{expected_text}' in '{actual}'"

    def assert_total_contains(self, expected_text: str) -> None:
        expect(self._grid().locator(self.TOTAL_ROW)).to_contain_text(expected_text)

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _fill_line_fields(self, **field_values: str) -> None:
        """Fill inline row fields. Keys are CSS selectors, values are the text to enter.
        Example: add_line(**{"input[name='qty']": "5", "input[name='price']": "100"})
        """
        for selector, value in field_values.items():
            field = self.page.locator(selector)
            field.triple_click()
            field.fill(value)

    def _save_line(self) -> None:
        try:
            self._grid().locator(self.LINE_SAVE_BTN).click(timeout=3_000)
        except Exception:
            pass
