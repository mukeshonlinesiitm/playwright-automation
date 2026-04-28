from playwright.sync_api import Page
from pages.base_page import BasePage
from components.data_table import DataTable
from components.modal_form import ModalForm
from components.confirm_dialog import ConfirmDialog
from components.toast import Toast


class MasterScreenPage(BasePage):
    """Generic base class for all ERP master (CRUD) screens.

    Composes DataTable + ModalForm + ConfirmDialog + Toast into a single
    reusable master screen. Concrete master screen pages inherit from this
    and override the selector constants.

    Usage:
        class ItemsPage(MasterScreenPage):
            URL = "/ref/master/items"
            TABLE_SELECTOR = "#itemsGrid"
            ADD_BTN_SELECTOR = "[data-testid='btn-add-item']"

    FORM_FIELDS should be overridden to map logical field names to CSS selectors:
        FORM_FIELDS = {
            "name": "input[name='itemName']",
            "code": "input[name='itemCode']",
            "category": "select[name='category']",
        }
    """

    # Override in subclasses
    URL: str = ""
    TABLE_SELECTOR: str = "table, .p-datatable, [data-testid='data-table']"
    ADD_BTN_SELECTOR: str = "button:has-text('Add'), button:has-text('New'), [data-testid='btn-add']"
    FORM_FIELDS: dict[str, str] = {}

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.table   = DataTable(page, self.TABLE_SELECTOR)
        self.form    = ModalForm(page)
        self.confirm = ConfirmDialog(page)
        self.toast   = Toast(page)

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    def navigate(self, url: str = "") -> None:
        target = url or self.URL
        self.goto(target)
        self.table.assert_table_visible()

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def search(self, keyword: str) -> None:
        self.table.search(keyword)

    def clear_search(self) -> None:
        self.table.clear_search()

    def assert_record_visible(self, text: str) -> None:
        self.table.assert_record_visible(text)

    def assert_record_not_visible(self, text: str) -> None:
        self.table.assert_record_not_visible(text)

    def assert_no_records(self) -> None:
        self.table.assert_no_records()

    def get_row_count(self) -> int:
        return self.table.get_row_count()

    # ------------------------------------------------------------------
    # Add New Record
    # ------------------------------------------------------------------

    def open_add_form(self) -> None:
        self.page.locator(self.ADD_BTN_SELECTOR).click()
        self.form.assert_open()

    def fill_form(self, **field_values: str) -> None:
        """Fill form fields using the FORM_FIELDS map defined in the subclass.

        Example:
            self.fill_form(name="Widget A", code="WA001", category="Electronics")

        Keys must match the keys in FORM_FIELDS. Unmapped fields are skipped with a warning.
        To use directly with selectors, call self.form.fill_text(selector, value).
        """
        for field_name, value in field_values.items():
            selector = self.FORM_FIELDS.get(field_name)
            if selector:
                self.form.fill_text(selector, value)
            else:
                print(f"[WARN] Field '{field_name}' not in FORM_FIELDS — skipped. "
                      f"Add it to {self.__class__.__name__}.FORM_FIELDS.")

    def save_form(self) -> None:
        self.form.submit()
        self.toast.assert_success()

    def cancel_form(self) -> None:
        self.form.cancel()

    def add_record(self, **field_values: str) -> None:
        """Full add flow: open form → fill → save → assert success toast."""
        self.open_add_form()
        self.fill_form(**field_values)
        self.save_form()

    # ------------------------------------------------------------------
    # Edit Record
    # ------------------------------------------------------------------

    def open_edit_form(self, record_text: str) -> None:
        self.table.click_edit_in_row(record_text)
        self.form.assert_open()

    def edit_record(self, record_text: str, **field_values: str) -> None:
        """Full edit flow: open edit form → update fields → save → assert success."""
        self.open_edit_form(record_text)
        self.fill_form(**field_values)
        self.save_form()

    def assert_form_field_value(self, field_name: str, expected: str) -> None:
        """Assert an open form field is pre-populated with the expected value."""
        selector = self.FORM_FIELDS.get(field_name, field_name)
        actual = self.form.get_field_value(selector)
        assert actual == expected, f"Field '{field_name}': expected '{expected}', got '{actual}'"

    # ------------------------------------------------------------------
    # Delete Record
    # ------------------------------------------------------------------

    def delete_record(self, record_text: str) -> None:
        """Full delete flow: click Delete → confirm → assert success toast."""
        self.table.click_delete_in_row(record_text)
        self.confirm.accept()
        self.toast.assert_success()
        self.wait_for_ajax()

    def delete_record_and_cancel(self, record_text: str) -> None:
        """Click Delete → cancel the confirmation dialog."""
        self.table.click_delete_in_row(record_text)
        self.confirm.reject()
