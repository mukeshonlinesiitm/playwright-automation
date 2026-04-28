"""Shared data fixtures for complex test scenarios.

These fixtures create test data before the test and clean it up after,
even if the test fails. Import them in test files that need pre-existing data.

Usage in a test file:
    from fixtures.data_fixtures import existing_item

    def test_something(items_page, existing_item):
        # existing_item is already in the database
        items_page.open_edit_form(existing_item["name"])
        ...
"""
import pytest
from utils.test_data import unique_name, unique_code


@pytest.fixture
def existing_item(items_page):
    """Yield a pre-created item record, delete it after the test."""
    item = {"name": unique_name("Item"), "code": unique_code("IT")}
    items_page.add_record(**item)
    yield item
    try:
        items_page.search(item["name"])
        if items_page.get_row_count() > 0:
            items_page.delete_record(item["name"])
    except Exception:
        pass


@pytest.fixture
def multiple_items(items_page):
    """Yield 3 pre-created item records, delete them after the test."""
    items = [{"name": unique_name(f"Item{i}"), "code": unique_code("IT")} for i in range(3)]
    for item in items:
        items_page.add_record(**item)
    yield items
    for item in items:
        try:
            items_page.search(item["name"])
            if items_page.get_row_count() > 0:
                items_page.delete_record(item["name"])
        except Exception:
            pass
