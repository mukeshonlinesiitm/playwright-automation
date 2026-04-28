from playwright.sync_api import Page
from pages.master.master_screen_page import MasterScreenPage
from utils.url_map import URLs


class ItemsPage(MasterScreenPage):
    """Page object for the Items master screen.

    Update URL, TABLE_SELECTOR, ADD_BTN_SELECTOR, and FORM_FIELDS
    after inspecting the real ERP screen in browser DevTools.
    """

    URL = URLs.ITEMS

    # Update after inspecting the real table element
    TABLE_SELECTOR   = "table, .p-datatable, [data-testid='items-table']"
    ADD_BTN_SELECTOR = "button:has-text('Add'), button:has-text('New Item'), [data-testid='btn-add-item']"

    # Map logical field names to the actual form input selectors
    # Update each selector after inspecting the Add/Edit modal in DevTools
    FORM_FIELDS = {
        "name":        "input[name='itemName'], input[placeholder*='Name'], #itemName",
        "code":        "input[name='itemCode'], input[placeholder*='Code'], #itemCode",
        "category":    "select[name='category'], #itemCategory",
        "unit":        "select[name='unit'], #itemUnit",
        "description": "textarea[name='description'], #itemDescription",
    }

    def __init__(self, page: Page) -> None:
        super().__init__(page)
