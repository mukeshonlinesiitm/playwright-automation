import os
import sys
import pytest
from pathlib import Path
from playwright.sync_api import Page, BrowserContext, Playwright

from utils.config import config

AUTH_STATE_FILE = Path(config.auth_state_file)


# ---------------------------------------------------------------------------
# Session-scoped: validate the saved auth state exists
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def auth_state() -> str:
    """Return the path to the saved SSO session state.

    If auth-state.json does not exist, abort with a clear message.
    Run `python setup_auth.py` to create it.
    """
    if not AUTH_STATE_FILE.exists():
        print(
            f"\n\nERROR: Auth state file not found: {AUTH_STATE_FILE}\n"
            "Please run:  python setup_auth.py\n"
            "Complete the SSO / MFA login in the browser that opens, then re-run tests.\n"
        )
        sys.exit(1)

    return str(AUTH_STATE_FILE)


# ---------------------------------------------------------------------------
# Function-scoped: fresh isolated context per test, pre-authenticated
# ---------------------------------------------------------------------------

@pytest.fixture
def auth_context(playwright: Playwright, auth_state: str) -> BrowserContext:
    """Each test gets a fresh browser context loaded with the saved SSO session."""
    browser = playwright.chromium.launch(
        headless=config.headless,
        slow_mo=config.slow_mo,
    )
    context = browser.new_context(
        viewport={"width": 1920, "height": 1080},
        storage_state=auth_state,
        ignore_https_errors=True,
        record_video_dir="test-results/videos" if os.environ.get("CI") else None,
    )
    context.set_default_timeout(config.default_timeout)

    yield context

    context.close()
    browser.close()


@pytest.fixture
def auth_page(auth_context: BrowserContext) -> Page:
    """Authenticated Page ready for tests. Screenshots on failure are automatic."""
    page = auth_context.new_page()
    page.set_default_timeout(config.default_timeout)
    yield page
    page.close()


# ---------------------------------------------------------------------------
# Role-based contexts (add more roles when needed)
# ---------------------------------------------------------------------------

@pytest.fixture
def admin_page(auth_page: Page) -> Page:
    """Alias for auth_page — default user assumed to be admin in dev environment."""
    return auth_page


# ---------------------------------------------------------------------------
# Pre-navigated page fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def items_page(auth_page: Page):
    from pages.master.items_page import ItemsPage
    screen = ItemsPage(auth_page)
    screen.navigate()
    return screen
