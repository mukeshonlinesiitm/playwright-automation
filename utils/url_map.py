class URLs:
    """Central registry of all ERP screen paths.
    Combine with config.base_url to get the full URL.
    Update paths after inspecting the real application navigation.
    """
    # Auth
    LOGIN = "/login"

    # Dashboard
    DASHBOARD = "/ref/dashboard"

    # Master screens
    ITEMS       = "/ref/master/items"
    SUPPLIERS   = "/ref/master/suppliers"
    CUSTOMERS   = "/ref/master/customers"
    CATEGORIES  = "/ref/master/categories"
    UNITS       = "/ref/master/units"

    # Transaction screens (complex)
    ORDERS      = "/ref/transactions/orders"
    INVOICES    = "/ref/transactions/invoices"
    RECEIPTS    = "/ref/transactions/receipts"

    # Report screens
    INVENTORY_REPORT = "/ref/reports/inventory"
    SALES_REPORT     = "/ref/reports/sales"
