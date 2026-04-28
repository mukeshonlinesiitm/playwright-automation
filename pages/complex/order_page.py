"""OrderPage — complex multi-tab ERP screen.

Typical layout:
  [Header Form]  (supplier, date, reference)
  [Tab: Lines]   [Tab: Notes]  [Tab: Attachments]
    └─ [Child Grid: Order Lines]

Add to this file as more fields and behaviours are discovered.
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from components.modal_form import ModalForm
from components.tab_panel import TabPanel
from components.child_grid import ChildGrid
from components.confirm_dialog import ConfirmDialog
from components.toast import Toast
from utils.url_map import URLs


class OrderPage(BasePage):
    """Page object for the Orders transaction screen."""

    URL = URLs.ORDERS

    # Header form selectors — update after inspecting the real screen
    SUPPLIER_DROPDOWN = "select[name='supplier'], [data-testid='supplier-dropdown']"
    ORDER_DATE_INPUT  = "input[name='orderDate'], [data-testid='order-date']"
    REFERENCE_INPUT   = "input[name='reference'], [data-testid='reference']"
    STATUS_LABEL      = ".order-status, [data-testid='order-status']"

    # Action buttons
    SAVE_DRAFT_BTN  = "button:has-text('Save Draft'), [data-testid='btn-save-draft']"
    SUBMIT_BTN      = "button:has-text('Submit'), [data-testid='btn-submit-order']"
    APPROVE_BTN     = "button:has-text('Approve'), [data-testid='btn-approve']"
    CANCEL_ORDER_BTN = "button:has-text('Cancel Order'), [data-testid='btn-cancel-order']"

    # Child grid selector for order lines
    LINES_GRID_SELECTOR = ".order-lines-grid, [data-testid='lines-grid'], #orderLinesTable"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.tabs        = TabPanel(page)
        self.lines_grid  = ChildGrid(page, self.LINES_GRID_SELECTOR)
        self.confirm     = ConfirmDialog(page)
        self.toast       = Toast(page)

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    def navigate(self) -> None:
        self.goto(self.URL)

    def open_new_order(self) -> None:
        self.page.locator("button:has-text('New Order'), [data-testid='btn-new-order']").click()
        self.wait_for_page_load()

    # ------------------------------------------------------------------
    # Header Form
    # ------------------------------------------------------------------

    def fill_header(self, supplier: str = "", date: str = "", reference: str = "") -> None:
        if supplier:
            self.page.locator(self.SUPPLIER_DROPDOWN).select_option(label=supplier)
        if date:
            self.fill_field(self.ORDER_DATE_INPUT, date)
        if reference:
            self.fill_field(self.REFERENCE_INPUT, reference)

    def get_status(self) -> str:
        return self.page.locator(self.STATUS_LABEL).inner_text().strip()

    # ------------------------------------------------------------------
    # Lines Tab
    # ------------------------------------------------------------------

    def switch_to_lines_tab(self) -> None:
        self.tabs.switch_to("Lines")

    def add_order_line(self, **line_fields: str) -> None:
        self.switch_to_lines_tab()
        self.lines_grid.add_line(**line_fields)

    def get_line_count(self) -> int:
        self.switch_to_lines_tab()
        return self.lines_grid.get_line_count()

    # ------------------------------------------------------------------
    # Notes Tab
    # ------------------------------------------------------------------

    def switch_to_notes_tab(self) -> None:
        self.tabs.switch_to("Notes")

    def fill_notes(self, notes: str) -> None:
        self.switch_to_notes_tab()
        self.fill_field("textarea[name='notes'], #orderNotes", notes)

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def save_draft(self) -> None:
        self.page.locator(self.SAVE_DRAFT_BTN).click()
        self.toast.assert_success()
        self.wait_for_ajax()

    def submit_order(self) -> None:
        self.page.locator(self.SUBMIT_BTN).click()
        self.confirm.accept()
        self.toast.assert_success()
        self.wait_for_ajax()

    def approve_order(self) -> None:
        self.page.locator(self.APPROVE_BTN).click()
        self.confirm.accept()
        self.toast.assert_success()
        self.wait_for_ajax()

    def cancel_order(self) -> None:
        self.page.locator(self.CANCEL_ORDER_BTN).click()
        self.confirm.accept()
        self.toast.assert_success()
        self.wait_for_ajax()

    # ------------------------------------------------------------------
    # Assertions
    # ------------------------------------------------------------------

    def assert_status(self, expected_status: str) -> None:
        expect(self.page.locator(self.STATUS_LABEL)).to_contain_text(expected_status)

    def assert_line_count(self, expected: int) -> None:
        self.lines_grid.assert_line_count(expected)
