"""
One-time manual login script for SSO / MFA authentication.

Run this script before running tests for the first time, or whenever
your session expires. It opens a real browser window so you can complete
the SSO login and MFA challenge manually.

Usage:
    python setup_auth.py

What it does:
    1. Opens a Chromium browser window at the app URL
    2. Waits for you to log in via SSO + MFA (no time limit)
    3. Detects when login is complete (dashboard is loaded)
    4. Saves browser cookies and session storage to auth-state.json
    5. Closes the browser

The saved auth-state.json is then used by all tests automatically.
Re-run this script whenever tests start failing with login/session errors.
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from utils.config import config
from utils.url_map import URLs

AUTH_STATE_FILE = Path(config.auth_state_file)
DASHBOARD_URL   = f"{config.base_url}{URLs.DASHBOARD}"
APP_URL         = config.base_url


def main() -> None:
    print("=" * 60)
    print("  SSO / MFA Session Setup")
    print("=" * 60)
    print(f"\nOpening browser at: {APP_URL}")
    print("\nPlease complete the SSO login and MFA in the browser.")
    print("The script will automatically detect when you are logged in.")
    print("DO NOT close the browser manually.\n")

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            slow_mo=config.slow_mo,
        )
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            ignore_https_errors=True,
        )
        page = context.new_page()
        page.set_default_timeout(config.default_timeout)

        # Navigate to the app — SSO will redirect to the identity provider
        page.goto(APP_URL, wait_until="domcontentloaded")

        print("Waiting for you to complete login...")
        print("(The browser will stay open until the dashboard is detected)\n")

        # Wait until the dashboard URL is reached — no timeout so MFA has all the time needed
        try:
            page.wait_for_url(f"**{URLs.DASHBOARD}**", timeout=0)
        except Exception:
            # Some ERPs land on a different URL after login — fallback: wait for a
            # known post-login element. Update the selector to something visible on
            # your dashboard (e.g. a nav menu, user avatar, or page title).
            page.wait_for_selector(
                ".dashboard, #main-nav, [data-testid='user-menu'], .user-avatar",
                timeout=0,
                state="visible",
            )

        # Save the authenticated session
        AUTH_STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        context.storage_state(path=str(AUTH_STATE_FILE))

        context.close()
        browser.close()

    print(f"\nSession saved to: {AUTH_STATE_FILE}")
    print("You can now run tests with: python -m pytest")
    print("=" * 60)


if __name__ == "__main__":
    main()
