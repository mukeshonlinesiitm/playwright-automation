"""CRUD test suite for the Items master screen.

Test isolation: every test generates unique uuid-based names so tests can
run in parallel and repeated runs do not need a database reset.

Before running: update ItemsPage selectors to match the real ERP screen.
"""
import pytest
from pages.master.items_page import ItemsPage
from utils.test_data import unique_name, unique_code


# ---------------------------------------------------------------------------
# Shared test data helpers
# ---------------------------------------------------------------------------

def make_item() -> dict:
    return {
        "name": unique_name("Item"),
        "code": unique_code("IT"),
    }


# ---------------------------------------------------------------------------
# Search Tests
# ---------------------------------------------------------------------------

class TestSearch:

    @pytest.mark.smoke
    @pytest.mark.search
    def test_search_returns_results(self, items_page: ItemsPage):
        """A broad search should return at least one record."""
        items_page.search("A")
        assert items_page.get_row_count() > 0

    @pytest.mark.search
    def test_search_no_match_shows_empty_state(self, items_page: ItemsPage):
        """A nonsense keyword should show the empty-state message."""
        items_page.search("ZZZNOMATCH_XYZ_99999")
        items_page.assert_no_records()

    @pytest.mark.search
    def test_clear_search_restores_records(self, items_page: ItemsPage):
        """Clearing the search should restore all records."""
        items_page.search("ZZZNOMATCH_XYZ_99999")
        items_page.clear_search()
        assert items_page.get_row_count() > 0, "Records should reappear after clearing search"


# ---------------------------------------------------------------------------
# Add Tests
# ---------------------------------------------------------------------------

class TestAddRecord:

    @pytest.mark.smoke
    @pytest.mark.crud
    def test_add_record_successfully(self, items_page: ItemsPage):
        """Happy path: fill Add form → save → new record appears in table."""
        item = make_item()

        items_page.add_record(**item)
        items_page.assert_record_visible(item["name"])

        # Cleanup
        items_page.delete_record(item["name"])

    @pytest.mark.crud
    def test_add_record_cancel_does_not_save(self, items_page: ItemsPage):
        """Cancelling the Add form must not persist any data."""
        item = make_item()

        items_page.open_add_form()
        items_page.fill_form(**item)
        items_page.cancel_form()

        items_page.search(item["name"])
        items_page.assert_no_records()

    @pytest.mark.crud
    def test_add_record_required_field_validation(self, items_page: ItemsPage):
        """Submitting an empty form should show validation errors, not close the modal."""
        items_page.open_add_form()
        items_page.page.locator(items_page.form.SAVE_BTN).click()

        # Modal must stay open when validation fails
        items_page.form.assert_open()
        items_page.form.assert_validation_error_visible()

        items_page.cancel_form()


# ---------------------------------------------------------------------------
# Edit Tests
# ---------------------------------------------------------------------------

class TestEditRecord:

    @pytest.fixture(autouse=True)
    def setup_item(self, items_page: ItemsPage):
        """Create a record before each test and delete it after."""
        self.item = make_item()
        items_page.add_record(**self.item)
        self.screen = items_page

        yield

        # Teardown — attempt cleanup with both original and updated names
        for name in [getattr(self, "updated_name", None), self.item["name"]]:
            if name:
                try:
                    self.screen.search(name)
                    if self.screen.get_row_count() > 0:
                        self.screen.delete_record(name)
                        break
                except Exception:
                    pass

    @pytest.mark.smoke
    @pytest.mark.crud
    def test_edit_record_successfully(self, items_page: ItemsPage):
        """Open Edit, change the name, save, verify the update persisted."""
        self.updated_name = unique_name("Edited")

        items_page.open_edit_form(self.item["name"])
        items_page.assert_form_field_value("name", self.item["name"])
        items_page.fill_form(name=self.updated_name)
        items_page.save_form()

        items_page.assert_record_visible(self.updated_name)

    @pytest.mark.crud
    def test_edit_record_cancel_preserves_original(self, items_page: ItemsPage):
        """Cancelling an edit must not change the record."""
        self.updated_name = self.item["name"]

        items_page.open_edit_form(self.item["name"])
        items_page.fill_form(name="SHOULD_NOT_SAVE")
        items_page.cancel_form()

        items_page.assert_record_visible(self.item["name"])


# ---------------------------------------------------------------------------
# Delete Tests
# ---------------------------------------------------------------------------

class TestDeleteRecord:

    @pytest.mark.smoke
    @pytest.mark.crud
    def test_delete_record_successfully(self, items_page: ItemsPage):
        """Create a record, delete it with confirmation, verify it is gone."""
        item = make_item()
        items_page.add_record(**item)

        items_page.delete_record(item["name"])

        items_page.search(item["name"])
        items_page.assert_no_records()

    @pytest.mark.crud
    def test_delete_cancel_keeps_record(self, items_page: ItemsPage):
        """Cancelling the delete confirmation must keep the record intact."""
        item = make_item()
        items_page.add_record(**item)

        items_page.delete_record_and_cancel(item["name"])

        items_page.assert_record_visible(item["name"])

        # Cleanup
        items_page.delete_record(item["name"])


# ---------------------------------------------------------------------------
# Validation Tests
# ---------------------------------------------------------------------------

class TestValidation:

    @pytest.mark.crud
    def test_duplicate_code_shows_error(self, items_page: ItemsPage):
        """Adding two records with the same code should fail with an error."""
        item = make_item()
        items_page.add_record(**item)

        # Try to add another record with the same code
        items_page.open_add_form()
        items_page.fill_form(name=unique_name("Dup"), code=item["code"])
        items_page.page.locator(items_page.form.SAVE_BTN).click()

        # Expect either a toast error OR a validation message
        try:
            items_page.toast.assert_error()
        except Exception:
            items_page.form.assert_validation_error_visible()

        items_page.cancel_form()

        # Cleanup
        items_page.delete_record(item["name"])
